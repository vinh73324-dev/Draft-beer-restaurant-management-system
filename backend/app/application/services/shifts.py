"""Dịch vụ nghiệp vụ: shifts. Không tự commit giao dịch."""

from app.domain.models import Shift
from app.domain.rules import ensure
from .common import audit, area_access, current_shift, serialize


def shift_receive(db, u, aid):
    area_access(db, u, aid)
    ensure(not current_shift(db, u), "Bạn đã nhận ca.")
    s = Shift(user_id=u.id, area_id=aid)
    db.add(s)
    db.flush()
    audit(db, u, "SHIFT_RECEIVE", f"Nhận khu vực {aid}")
    return serialize(s)
