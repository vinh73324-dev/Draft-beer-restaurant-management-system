"""Phụ thuộc dùng chung cho các endpoint nghiệp vụ."""

from app.application import services as svc
from app.infrastructure.db import transaction
from app.domain.roles import ROLES


def user_view(u):
    name, station = ROLES.get(u.role_code, ("Chưa phân quyền", None))
    return dict(
        {k: getattr(u, k) for k in ("id", "username", "name", "role_code")},
        role_name=name,
        station_name=station,
    )


def mutation(req, u, key, data, fn):
    with transaction() as db:
        return svc.idempotent(
            db, u, key, req.url.path, data.model_dump() if data else {}, lambda: fn(db)
        )
