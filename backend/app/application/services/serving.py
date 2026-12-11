"""Dịch vụ nghiệp vụ: serving. Không tự commit giao dịch."""

from app.domain.models import (
    CustomerOrder,
    ItemChange,
    MenuItem,
    OrderItem,
    ServiceTask,
    TableSession,
    now,
)
from app.domain.rules import ensure, version, next_item
from app.infrastructure.repositories import get, payment
from .common import audit, role, session_access, bump, session_view, station_view


def station_item(db, u, iid, data):
    i = get(db, OrderItem, iid)
    role(u, i.station)
    o = get(db, CustomerOrder, i.order_id)
    s = get(db, TableSession, o.session_id)
    version(s, data.expected_version)
    ensure(s.status == "ACTIVE", "Phiên đã kết thúc.")
    p = payment(db, s.id)
    ensure(
        not p or p.status not in ("PENDING", "CONFIRMED"), "Phiên đang khóa thanh toán."
    )
    if data.status in ("APPROVE_CHANGE", "REJECT_CHANGE"):
        ensure(i.pending_qty is not None, "Không có điều chỉnh chờ duyệt.")
        if data.status == "APPROVE_CHANGE":
            if i.pending_qty == 0:
                i.status = "CANCELLED"
            else:
                i.qty = i.pending_qty
            bump(s, True)
        db.add(
            ItemChange(
                item_id=i.id, actor_id=u.id, detail=f"{data.status}: {i.pending_reason}"
            )
        )
        i.pending_qty = None
        i.pending_reason = ""
    else:
        ensure(i.pending_qty is None, "Giải quyết điều chỉnh trước.")
        next_item(i.status, data.status)
        i.status = data.status
        if data.status == "UNAVAILABLE":
            get(db, MenuItem, i.menu_item_id).available = False
            db.add(
                ServiceTask(
                    session_id=s.id,
                    item_id=i.id,
                    kind="UNAVAILABLE",
                    description=data.reason or "Bếp/quầy báo không thể phục vụ",
                    created_by=u.id,
                    affected_qty=i.qty,
                )
            )
    i.updated_at = now()
    bump(s)
    audit(db, u, "PREPARATION", f"Món #{iid}: {data.status}", s.id)
    db.flush()
    return station_view(session_view(db, s), u.role_code)


def serve(db, u, iid, data):
    i = get(db, OrderItem, iid)
    s = session_access(
        db, u, get(db, CustomerOrder, i.order_id).session_id, data.expected_version
    )
    ensure(
        i.status == "READY" and i.pending_qty is None,
        "Chỉ xác nhận món sẵn sàng, không có điều chỉnh chờ.",
    )
    i.status = "SERVED"
    i.updated_at = now()
    bump(s)
    audit(db, u, "SERVED", f"Đã giao đủ {i.qty} {i.unit} {i.name}", s.id)
    db.flush()
    return session_view(db, s)


def task_create(db, u, sid, data):
    s = session_access(db, u, sid, data.expected_version)
    if data.item_id:
        i = get(db, OrderItem, data.item_id)
        ensure(
            get(db, CustomerOrder, i.order_id).session_id == sid,
            "Món không thuộc phiên.",
            422,
        )
        ensure(data.affected_qty <= i.qty, "Số lượng ảnh hưởng vượt dòng món.", 422)
    t = ServiceTask(
        session_id=sid,
        item_id=data.item_id,
        kind=data.kind,
        description=data.description,
        affected_qty=data.affected_qty,
        created_by=u.id,
    )
    db.add(t)
    bump(s)
    audit(db, u, "TASK_CREATE", data.description, sid)
    db.flush()
    return session_view(db, s)


def task_resolve(db, u, tid, data):
    t = get(db, ServiceTask, tid)
    if u.role_code == "MANAGER":
        s = get(db, TableSession, t.session_id)
        version(s, data.expected_version)
        ensure(s.status == "ACTIVE", "Phiên đã kết thúc.")
    else:
        s = session_access(db, u, t.session_id, data.expected_version)
    ensure(t.status == "OPEN", "Yêu cầu đã xử lý.")
    t.status = "RESOLVED"
    t.resolution = data.resolution
    t.resolved_by = u.id
    t.resolved_at = now()
    bump(s)
    audit(db, u, "TASK_RESOLVE", data.resolution, s.id)
    db.flush()
    return session_view(db, s)
