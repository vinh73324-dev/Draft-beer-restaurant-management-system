"""Phụ thuộc dùng chung cho các endpoint nghiệp vụ."""

from app.application import services as svc
from app.infrastructure.db import transaction


def user_view(u):
    return {k: getattr(u, k) for k in ("id", "username", "name", "role_code")}


def mutation(req, u, key, data, fn):
    with transaction() as db:
        return svc.idempotent(
            db, u, key, req.url.path, data.model_dump() if data else {}, lambda: fn(db)
        )
