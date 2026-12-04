"""Dịch vụ nghiệp vụ: orders. Không tự commit giao dịch."""

from app.domain.models import CustomerOrder, ItemChange, MenuItem, OrderItem, now
from app.domain.rules import ensure
from app.infrastructure.repositories import get, rows
from .common import audit, session_access, bump, session_view


def create_order(db, u, sid, data):
    s = session_access(db, u, sid, data.expected_version, True)
    o = CustomerOrder(session_id=sid, origin_session_id=sid, created_by=u.id)
    db.add(o)
    db.flush()
    for row in data.items:
        m = get(db, MenuItem, row.menu_item_id)
        ensure(m.available, f"{m.name} vừa hết hoặc ngừng bán.", 409)
        db.add(
            OrderItem(
                order_id=o.id,
                menu_item_id=m.id,
                name=m.name,
                unit=m.unit,
                station=m.station,
                qty=row.qty,
                unit_price=m.price,
                note=row.note,
            )
        )
    bump(s, True)
    audit(db, u, "ORDER_CREATE", f"Tạo lượt gọi #{o.id}", sid)
    db.flush()
    return {"order_id": o.id, "session": session_view(db, s)}


def send_order(db, u, oid, data):
    o = get(db, CustomerOrder, oid)
    s = session_access(db, u, o.session_id, data.expected_version, True)
    its = rows(db, OrderItem, OrderItem.order_id == oid)
    ensure(
        any(i.status == "DRAFT" for i in its), "Phiếu đã gửi hoặc không có món nháp."
    )
    for i in its:
        if i.status == "DRAFT":
            ensure(
                get(db, MenuItem, i.menu_item_id).available,
                f"{i.name} vừa hết. Hãy điều chỉnh phiếu.",
            )
            i.status = "SENT"
            i.updated_at = now()
    o.sent_at = now()
    bump(s)
    audit(db, u, "ORDER_SEND", f"Gửi lượt #{oid} tới bếp/quầy", s.id)
    db.flush()
    return session_view(db, s)


def change_item(db, u, iid, data):
    i = get(db, OrderItem, iid)
    o = get(db, CustomerOrder, i.order_id)
    s = session_access(db, u, o.session_id, data.expected_version, True)
    ensure(
        i.status not in ("CANCELLED", "SERVED"),
        "Món đã phục vụ/hủy. Hãy ghi sự cố để xử lý.",
    )
    ensure(i.pending_qty is None, "Món có điều chỉnh đang chờ duyệt.")
    before = f"{i.qty} / {i.status}"
    if i.status in ("PREPARING", "READY"):
        i.pending_qty = data.qty
        i.pending_reason = data.reason
    else:
        if data.qty == 0:
            i.status = "CANCELLED"
        else:
            ensure(
                i.status != "UNAVAILABLE",
                "Món không thể phục vụ: hủy và tạo món thay thế.",
            )
            i.qty = data.qty
        bump(s, True)
    i.updated_at = now()
    db.add(
        ItemChange(
            item_id=i.id,
            actor_id=u.id,
            detail=f"{before} -> yêu cầu {data.qty}. {data.reason}",
        )
    )
    bump(s)
    audit(db, u, "ITEM_CHANGE", f"Món #{iid}: {data.reason}", s.id)
    db.flush()
    return session_view(db, s)
