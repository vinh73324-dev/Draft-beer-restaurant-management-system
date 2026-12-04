"""Dịch vụ nghiệp vụ: payments. Không tự commit giao dịch."""

from app.domain.models import PaymentRequest, ServiceTask, TableSession, now
from app.domain.rules import ensure, version
from app.infrastructure.repositories import get, rows, tables, payment
from .common import audit, role, session_access, bump, total, session_view, unresolved


def request_payment(db, u, sid, data):
    s = session_access(db, u, sid, data.expected_version)
    p = payment(db, sid)
    if p and p.status == "PENDING":
        return session_view(db, s)
    ensure(not p or p.status != "CONFIRMED", "Phiên đã được xác nhận thanh toán.")
    ensure(
        not unresolved(db, sid), "Còn món chưa phục vụ hoặc điều chỉnh chưa giải quyết."
    )
    ensure(
        not rows(
            db, ServiceTask, ServiceTask.session_id == sid, ServiceTask.status == "OPEN"
        ),
        "Còn sự cố/yêu cầu chăm sóc chưa xử lý.",
    )
    ensure(total(db, sid) > 0, "Phiên chưa có số tiền cần thanh toán.")
    db.add(
        PaymentRequest(
            session_id=sid,
            requested_by=u.id,
            amount=total(db, sid),
            bill_revision=s.bill_revision,
        )
    )
    for t in tables(db, sid):
        t.status = "AWAITING_PAYMENT"
        t.version += 1
    bump(s)
    audit(db, u, "PAYMENT_REQUEST", "Gửi thu ngân đối soát", sid)
    db.flush()
    return session_view(db, s)


def cancel_payment(db, u, sid, data):
    s = session_access(db, u, sid, data.expected_version)
    p = payment(db, sid)
    ensure(p and p.status == "PENDING", "Chỉ hủy yêu cầu đang chờ.")
    p.status = "CANCELLED"
    p.reason = data.reason
    for t in tables(db, sid):
        t.status = "IN_SERVICE"
        t.version += 1
    bump(s)
    audit(db, u, "PAYMENT_CANCEL", data.reason, sid)
    db.flush()
    return session_view(db, s)


def review_payment(db, u, pid, data):
    role(u, "CASHIER")
    p = get(db, PaymentRequest, pid)
    s = get(db, TableSession, p.session_id)
    version(s, data.expected_version)
    ensure(
        p.status == "PENDING" and s.status == "ACTIVE",
        "Yêu cầu đã xử lý hoặc phiên không hoạt động.",
    )
    ensure(
        p.bill_revision == s.bill_revision and p.amount == total(db, s.id),
        "Tạm tính đã thay đổi. Yêu cầu kiểm tra lại.",
    )
    ensure(
        not unresolved(db, s.id)
        and not rows(
            db,
            ServiceTask,
            ServiceTask.session_id == s.id,
            ServiceTask.status == "OPEN",
        ),
        "Còn công việc chưa hoàn tất.",
    )
    if data.approve:
        ensure(data.amount == p.amount, "Số tiền không khớp.", 422)
        ensure(data.method in ("CASH", "TRANSFER"), "Chọn phương thức hợp lệ.", 422)
        p.status = "CONFIRMED"
        p.method = data.method
        p.reference = data.reference
    else:
        ensure(bool(data.reason.strip()), "Nhập lý do từ chối.", 422)
        p.status = "REJECTED"
        p.reason = data.reason
        for t in tables(db, s.id):
            t.status = "IN_SERVICE"
            t.version += 1
    p.reviewed_by = u.id
    p.reviewed_at = now()
    bump(s)
    audit(db, u, "PAYMENT_" + p.status, data.reason or f"Xác nhận {p.amount}", s.id)
    db.flush()
    return session_view(db, s)
