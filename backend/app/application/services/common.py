"""Dịch vụ nghiệp vụ: common. Không tự commit giao dịch."""

from datetime import datetime
from decimal import Decimal
import hashlib
import json
from sqlalchemy import select
from app.domain.models import (
    ActionLog,
    Assignment,
    CustomerOrder,
    DiningTable,
    Idempotency,
    Occupancy,
    OrderItem,
    PaymentRequest,
    ServiceTask,
    Shift,
    TableSession,
)
from app.domain.rules import ensure, version
from app.infrastructure.repositories import get, rows, items, tables, payment


def audit(db, u, action, detail, sid=None):
    db.add(ActionLog(actor_id=u.id, session_id=sid, action=action, detail=detail))


def role(u, *roles):
    ensure(u.role_code in roles, "Bạn không có quyền thực hiện thao tác này.", 403)


def area_access(db, u, aid):
    role(u, "WAITER")
    ensure(
        db.get(Assignment, (u.id, aid)) is not None,
        "Bạn chưa được phân công khu vực này.",
        403,
    )


def current_shift(db, u):
    return db.scalar(
        select(Shift).where(Shift.user_id == u.id, Shift.handed_at.is_(None))
    )


def session_access(db, u, sid, expected=None, mutable=False):
    role(u, "WAITER")
    s = get(db, TableSession, sid)
    ensure(s.status == "ACTIVE", "Phiên đã kết thúc hoặc đã gộp.")
    ensure(s.assigned_to == u.id, "Phiên đang do nhân viên khác phụ trách.", 403)
    ensure(current_shift(db, u) is not None, "Hãy nhận ca trước khi thao tác.", 403)
    if expected is not None:
        version(s, expected)
    if mutable:
        p = payment(db, sid)
        ensure(
            not p or p.status not in ("PENDING", "CONFIRMED"),
            "Phiên đang khóa thanh toán. Hủy yêu cầu chờ trước khi gọi thêm.",
        )
    return s


def bump(s, bill=False):
    s.version += 1
    if bill:
        s.bill_revision += 1


def total(db, sid):
    return sum(
        (i.unit_price * i.qty for i in items(db, sid) if i.status != "CANCELLED"),
        Decimal(0),
    )


def serialize(obj):
    return {
        c.name: (
            v.isoformat() + "Z"
            if isinstance(v, datetime)
            else str(v) if isinstance(v, Decimal) else v
        )
        for c in obj.__table__.columns
        if (v := getattr(obj, c.name)) is not ...
    }


def session_view(db, s):
    d = serialize(s)
    d["tables"] = [serialize(t) for t in tables(db, s.id)]
    d["items"] = [serialize(i) for i in items(db, s.id)]
    d["orders"] = [
        serialize(o) for o in rows(db, CustomerOrder, CustomerOrder.session_id == s.id)
    ]
    d["tasks"] = [
        serialize(t) for t in rows(db, ServiceTask, ServiceTask.session_id == s.id)
    ]
    p = payment(db, s.id)
    d["payment"] = serialize(p) if p else None
    d["total"] = str(total(db, s.id))
    return d


def session_views(db, sessions):
    """Read the workspace sessions in batches; mutation views remain unchanged."""
    if not sessions:
        return []
    views = {
        s.id: dict(
            serialize(s),
            tables=[],
            items=[],
            orders=[],
            tasks=[],
            payment=None,
            total="0",
        )
        for s in sessions
    }
    ids = list(views)
    for sid, table in db.execute(
        select(Occupancy.session_id, DiningTable)
        .join(DiningTable, DiningTable.id == Occupancy.table_id)
        .where(Occupancy.session_id.in_(ids))
        .order_by(DiningTable.id)
    ):
        views[sid]["tables"].append(serialize(table))
    order_sessions = {}
    for order in db.scalars(
        select(CustomerOrder)
        .where(CustomerOrder.session_id.in_(ids))
        .order_by(CustomerOrder.id)
    ):
        order_sessions[order.id] = order.session_id
        views[order.session_id]["orders"].append(serialize(order))
    totals = {sid: Decimal(0) for sid in ids}
    for item in db.scalars(
        select(OrderItem)
        .where(OrderItem.order_id.in_(order_sessions))
        .order_by(OrderItem.id)
    ):
        sid = order_sessions[item.order_id]
        views[sid]["items"].append(serialize(item))
        if item.status != "CANCELLED":
            totals[sid] += item.unit_price * item.qty
    for task in db.scalars(
        select(ServiceTask)
        .where(ServiceTask.session_id.in_(ids))
        .order_by(ServiceTask.id)
    ):
        views[task.session_id]["tasks"].append(serialize(task))
    for payment_request in db.scalars(
        select(PaymentRequest)
        .where(PaymentRequest.session_id.in_(ids))
        .order_by(PaymentRequest.id.desc())
    ):
        if views[payment_request.session_id]["payment"] is None:
            views[payment_request.session_id]["payment"] = serialize(payment_request)
    for sid, amount in totals.items():
        views[sid]["total"] = str(amount)
    return list(views.values())


def station_view(view, station):
    """Bếp/quầy chỉ nhận phiếu đã gửi tại trạm; không nhận dữ liệu thu tiền."""
    items_at_station = [
        {k: v for k, v in item.items() if k != "unit_price"}
        for item in view["items"]
        if item["station"] == station and item["status"] != "DRAFT"
    ]
    order_ids = {item["order_id"] for item in items_at_station}
    return {
        "id": view["id"],
        "version": view["version"],
        "guest_count": view["guest_count"],
        "opened_at": view["opened_at"],
        "tables": [{k: t[k] for k in ("id", "code")} for t in view["tables"]],
        "items": items_at_station,
        "orders": [
            {k: o[k] for k in ("id", "sent_at")}
            for o in view["orders"]
            if o["id"] in order_ids
        ],
    }


def unresolved(db, sid):
    return [
        i
        for i in items(db, sid)
        if i.status not in ("SERVED", "CANCELLED") or i.pending_qty is not None
    ]


def idempotent(db, u, key, path, body, fn):
    ensure(
        bool(key) and len(key) <= 100, "Cần mã yêu cầu hợp lệ (Idempotency-Key).", 422
    )
    fp = hashlib.sha256(
        json.dumps({"path": path, "body": body}, sort_keys=True, default=str).encode()
    ).hexdigest()
    old = db.scalar(
        select(Idempotency).where(
            Idempotency.actor_id == u.id, Idempotency.request_key == key
        )
    )
    if old:
        ensure(old.fingerprint == fp, "Mã yêu cầu đã dùng cho nội dung khác.")
        return json.loads(old.result)
    result = fn()
    db.add(
        Idempotency(
            actor_id=u.id,
            request_key=key,
            fingerprint=fp,
            result=json.dumps(result, default=str),
        )
    )
    return result
