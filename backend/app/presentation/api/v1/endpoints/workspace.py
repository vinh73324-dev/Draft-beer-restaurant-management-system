"""Endpoint module Không gian làm việc."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from app.domain.models import (
    ActionLog,
    Area,
    Assignment,
    DiningTable,
    Handover,
    MenuCategory,
    MenuItem,
    Occupancy,
    SessionTable,
    TableSession,
    User,
    now,
)
from app.infrastructure import repositories as repo
from app.application import services as svc
from app.infrastructure.db import transaction
from app.infrastructure.security import current_user
from app.presentation.api.dependencies import user_view

router = APIRouter(tags=["Không gian làm việc"])


@router.get("/api/v1/workspace")
def workspace(u=Depends(current_user)):
    # One read transaction returns a coherent UI payload; mutations use the same lock
    # so separate table/session/task reads cannot straddle an application mutation.
    with transaction() as db:
        aids = list(
            db.scalars(select(Assignment.area_id).where(Assignment.user_id == u.id))
        )
        ts = repo.rows(db, DiningTable)
        if u.role_code == "WAITER":
            ts = [t for t in ts if t.area_id in aids]
        sids = {
            o.session_id
            for o in db.scalars(select(Occupancy))
            if any(t.id == o.table_id for t in ts)
        }
        sessions = [
            svc.session_view(db, repo.get(db, TableSession, sid))
            for sid in sorted(sids)
        ]
        if u.role_code in ("KITCHEN", "BAR"):
            for s in sessions:
                s["items"] = [i for i in s["items"] if i["station"] == u.role_code]
        sh = svc.current_shift(db, u)
        hs = (
            repo.rows(
                db, Handover, (Handover.from_user == u.id) | (Handover.to_user == u.id)
            )
            if u.role_code == "WAITER"
            else []
        )
        history_ids = {
            l.session_id
            for l in repo.rows(db, SessionTable)
            if any(t.id == l.table_id for t in ts)
        }
        log_rows = list(db.scalars(select(ActionLog).order_by(ActionLog.id.desc())))
        if u.role_code == "WAITER":
            log_rows = [
                a for a in log_rows if a.session_id in history_ids or a.actor_id == u.id
            ]
        return {
            "user": user_view(u),
            "areas": [
                svc.serialize(a)
                for a in repo.rows(db, Area)
                if u.role_code != "WAITER" or a.id in aids
            ],
            "tables": [svc.serialize(t) for t in ts],
            "sessions": sessions,
            "shift": svc.serialize(sh) if sh else None,
            "categories": [svc.serialize(c) for c in repo.rows(db, MenuCategory)],
            "menu": [svc.serialize(m) for m in repo.rows(db, MenuItem)],
            "team": [
                user_view(x)
                for x in repo.rows(
                    db, User, User.role_code == "WAITER", User.is_active.is_(True)
                )
            ],
            "handovers": [svc.serialize(h) for h in hs],
            "logs": [
                dict(svc.serialize(a), actor=repo.get(db, User, a.actor_id).name)
                for a in log_rows[:100]
            ],
            "as_of": now().isoformat() + "Z",
        }
