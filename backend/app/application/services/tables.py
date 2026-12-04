"""Dịch vụ nghiệp vụ: tables. Không tự commit giao dịch."""

from app.domain.models import (
    CustomerOrder,
    DiningTable,
    Occupancy,
    ServiceTask,
    SessionTable,
    TableSession,
    now,
)
from app.domain.rules import ensure, version
from app.infrastructure.repositories import get, rows, tables, payment
from .common import (
    audit,
    area_access,
    current_shift,
    session_access,
    bump,
    total,
    serialize,
    session_view,
    unresolved,
)


def open_table(db, u, tid, data):
    t = get(db, DiningTable, tid)
    area_access(db, u, t.area_id)
    ensure(current_shift(db, u) is not None, "Hãy nhận ca trước.", 403)
    version(t, data.expected_version)
    ensure(
        t.status == "EMPTY" and not db.get(Occupancy, tid),
        "Bàn vừa có khách hoặc chưa dọn xong.",
    )
    ensure(data.guest_count <= t.capacity, "Số khách vượt sức chứa.", 422)
    s = TableSession(
        assigned_to=u.id, opened_by=u.id, guest_count=data.guest_count, note=data.note
    )
    db.add(s)
    db.flush()
    db.add_all(
        [
            Occupancy(table_id=tid, session_id=s.id),
            SessionTable(table_id=tid, session_id=s.id),
        ]
    )
    t.status = "IN_SERVICE"
    t.version += 1
    audit(db, u, "OPEN", f"Mở {t.code}, {s.guest_count} khách", s.id)
    db.flush()
    return session_view(db, s)


def release(db, t, sid):
    for link in rows(
        db,
        SessionTable,
        SessionTable.table_id == t.id,
        SessionTable.session_id == sid,
        SessionTable.released_at.is_(None),
    ):
        link.released_at = now()
    db.delete(get(db, Occupancy, t.id))
    t.status = "CLEANING"
    t.version += 1


def transfer(db, u, sid, data):
    s = session_access(db, u, sid, data.expected_version, True)
    t = get(db, DiningTable, data.target_table_id)
    area_access(db, u, t.area_id)
    version(t, data.target_version)
    ensure(
        t.status == "EMPTY" and not db.get(Occupancy, t.id), "Bàn đích không còn trống."
    )
    ensure(t.capacity >= s.guest_count, "Bàn đích không đủ sức chứa.", 422)
    for src in tables(db, sid):
        release(db, src, sid)
    db.flush()
    db.add_all(
        [
            Occupancy(table_id=t.id, session_id=sid),
            SessionTable(table_id=t.id, session_id=sid),
        ]
    )
    t.status = "IN_SERVICE"
    t.version += 1
    bump(s)
    audit(db, u, "TRANSFER", f"Chuyển sang {t.code}; bàn nguồn chờ dọn", sid)
    db.flush()
    return session_view(db, s)


def merge(db, u, sid, data):
    ensure(sid != data.target_session_id, "Không gộp phiên với chính nó.", 422)
    s = session_access(db, u, sid, data.expected_version, True)
    d = session_access(db, u, data.target_session_id, data.target_version, True)
    ts = tables(db, sid) + tables(db, d.id)
    ensure(
        s.guest_count + d.guest_count <= sum(t.capacity for t in ts),
        "Nhóm bàn không đủ chỗ.",
        422,
    )
    for t in tables(db, sid):
        for link in rows(
            db,
            SessionTable,
            SessionTable.table_id == t.id,
            SessionTable.released_at.is_(None),
        ):
            link.released_at = now()
        get(db, Occupancy, t.id).session_id = d.id
        db.add(SessionTable(table_id=t.id, session_id=d.id))
        t.version += 1
    for o in rows(db, CustomerOrder, CustomerOrder.session_id == sid):
        o.session_id = d.id
    for task in rows(db, ServiceTask, ServiceTask.session_id == sid):
        task.session_id = d.id
    d.guest_count += s.guest_count
    d.note += "\n[Gộp phiên " + str(sid) + "] " + s.note
    bump(d, True)
    s.status = "MERGED"
    s.merged_into = d.id
    s.closed_at = now()
    bump(s)
    audit(db, u, "MERGE", f"Gộp phiên {sid} vào {d.id}, giữ nguồn gốc phiếu", d.id)
    db.flush()
    return session_view(db, d)


def close_session(db, u, sid, data):
    s = session_access(db, u, sid, data.expected_version)
    p = payment(db, sid)
    ensure(
        p
        and p.status == "CONFIRMED"
        and p.bill_revision == s.bill_revision
        and p.amount == total(db, sid),
        "Chưa có xác nhận đúng tạm tính hiện tại.",
    )
    ensure(
        not unresolved(db, sid)
        and not rows(
            db, ServiceTask, ServiceTask.session_id == sid, ServiceTask.status == "OPEN"
        ),
        "Còn công việc chưa hoàn tất.",
    )
    ensure(data.guests_left, "Cần xác nhận khách đã rời bàn.", 422)
    for t in tables(db, sid):
        release(db, t, sid)
    s.status = "CLOSED"
    s.closed_at = now()
    bump(s)
    audit(db, u, "CLOSE", "Kết thúc; bàn chờ dọn", sid)
    db.flush()
    return session_view(db, s)


def clean_table(db, u, tid, data):
    ensure(
        current_shift(db, u) is not None, "Hãy nhận ca trước khi xác nhận dọn bàn.", 403
    )
    t = get(db, DiningTable, tid)
    area_access(db, u, t.area_id)
    version(t, data.expected_version)
    ensure(
        t.status == "CLEANING" and not db.get(Occupancy, tid),
        "Bàn không ở trạng thái chờ dọn.",
    )
    t.status = "EMPTY"
    t.version += 1
    audit(db, u, "CLEAN", f"Dọn xong {t.code}")
    return serialize(t)
