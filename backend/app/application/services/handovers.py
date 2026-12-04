"""Dịch vụ nghiệp vụ: handovers. Không tự commit giao dịch."""

import hashlib
import json
from app.domain.models import Assignment, Handover, Shift, TableSession, User, now
from app.domain.rules import ensure
from app.infrastructure.repositories import get, rows, tables
from .common import audit, role, current_shift, bump, serialize, session_view


def snapshot(db, uid):
    return [
        {"id": s.id, "version": s.version, "view": session_view(db, s)}
        for s in rows(
            db,
            TableSession,
            TableSession.assigned_to == uid,
            TableSession.status == "ACTIVE",
        )
    ]


def snapshot_hash(data):
    return hashlib.sha256(
        json.dumps(data, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def handover_create(db, u, data):
    role(u, "WAITER")
    sh = current_shift(db, u)
    ensure(sh is not None, "Chưa có ca để bàn giao.")
    to = get(db, User, data.recipient_id)
    ensure(
        to.id != u.id and to.is_active and to.role_code == "WAITER",
        "Người nhận không hợp lệ.",
        422,
    )
    ensure(
        not rows(
            db, Handover, Handover.from_user == u.id, Handover.status == "PENDING"
        ),
        "Đã có bàn giao đang chờ. Hủy hoặc chờ người nhận.",
    )
    snap = snapshot(db, u.id)
    h = Handover(
        shift_id=sh.id,
        from_user=u.id,
        to_user=to.id,
        note=data.note,
        snapshot=json.dumps(snap, ensure_ascii=False),
    )
    db.add(h)
    db.flush()
    audit(db, u, "HANDOVER_REQUEST", f"Chờ {to.name} tiếp nhận")
    return serialize(h)


def handover_accept(db, u, hid, data):
    h = get(db, Handover, hid)
    ensure(h.to_user == u.id, "Chỉ người nhận được tiếp nhận.", 403)
    ensure(h.status == "PENDING", "Bàn giao đã được xử lý.")
    live = snapshot(db, h.from_user)
    ensure(
        snapshot_hash(live) == snapshot_hash(json.loads(h.snapshot)),
        "Công việc đã thay đổi. Người giao cần hủy và tạo lại bản bàn giao.",
    )
    for x in live:
        s = get(db, TableSession, x["id"])
        for t in tables(db, s.id):
            ensure(
                db.get(Assignment, (u.id, t.area_id)) is not None,
                "Người nhận chưa có quyền khu vực của bàn.",
                403,
            )
        s.assigned_to = u.id
        bump(s)
    sh = get(db, Shift, h.shift_id)
    ensure(sh.handed_at is None, "Ca đã kết thúc.")
    sh.handed_at = now()
    if not current_shift(db, u):
        db.add(Shift(user_id=u.id, area_id=sh.area_id))
    h.status = "ACCEPTED"
    h.accepted_at = now()
    audit(db, u, "HANDOVER_ACCEPT", h.note)
    db.flush()
    return serialize(h)


def handover_cancel(db, u, hid):
    h = get(db, Handover, hid)
    ensure(h.from_user == u.id, "Chỉ người gửi được hủy.", 403)
    ensure(h.status == "PENDING", "Bàn giao đã xử lý.")
    h.status = "CANCELLED"
    audit(db, u, "HANDOVER_CANCEL", f"Hủy bàn giao #{hid}")
    return serialize(h)
