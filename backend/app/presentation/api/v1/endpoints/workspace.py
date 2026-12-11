"""Endpoint module Không gian làm việc."""

from fastapi import APIRouter, Depends
from sqlalchemy import select, or_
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
from app.application.services.common import session_views, station_view
from app.domain.roles import ROLES
from app.infrastructure.db import transaction
from app.infrastructure.security import current_user
from app.presentation.api.dependencies import user_view

router = APIRouter(tags=["Không gian làm việc"])


@router.get("/api/v1/workspace")
def workspace(u=Depends(current_user)):
    svc.role(u, *ROLES)
    station = u.role_code in ("KITCHEN", "BAR")
    # One read transaction returns a coherent UI payload; mutations use the same lock
    # so separate table/session/task reads cannot straddle an application mutation.
    with transaction() as db:
        aids = list(
            db.scalars(select(Assignment.area_id).where(Assignment.user_id == u.id))
        )
        ts = repo.rows(db, DiningTable)
        if u.role_code == "WAITER":
            ts = [t for t in ts if t.area_id in aids]
        table_ids = {t.id for t in ts}
        sids = {
            o.session_id
            for o in db.scalars(select(Occupancy))
            if o.table_id in table_ids
        }
        sessions = session_views(
            db,
            list(
                db.scalars(
                    select(TableSession)
                    .where(TableSession.id.in_(sids))
                    .order_by(TableSession.id)
                )
            ),
        )
        if station:
            sessions = [station_view(s, u.role_code) for s in sessions]
            sessions = [s for s in sessions if s["items"]]
        sh = svc.current_shift(db, u)
        hs = (
            repo.rows(
                db, Handover, (Handover.from_user == u.id) | (Handover.to_user == u.id)
            )
            if u.role_code == "WAITER"
            else []
        )
        log_query = select(ActionLog, User.name).join(
            User, User.id == ActionLog.actor_id
        )
        if u.role_code == "WAITER":
            history_ids = select(SessionTable.session_id).where(
                SessionTable.table_id.in_(table_ids)
            )
            log_query = log_query.where(
                or_(ActionLog.session_id.in_(history_ids), ActionLog.actor_id == u.id)
            )
        elif station:
            log_query = log_query.where(ActionLog.actor_id == u.id)
        log_rows = db.execute(log_query.order_by(ActionLog.id.desc()).limit(100)).all()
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
            "menu": (
                [] if station else [svc.serialize(m) for m in repo.rows(db, MenuItem)]
            ),
            "team": (
                []
                if station
                else [
                    user_view(x)
                    for x in repo.rows(
                        db, User, User.role_code == "WAITER", User.is_active.is_(True)
                    )
                ]
            ),
            "handovers": [svc.serialize(h) for h in hs],
            "logs": [dict(svc.serialize(a), actor=name) for a, name in log_rows],
            "as_of": now().isoformat() + "Z",
        }
