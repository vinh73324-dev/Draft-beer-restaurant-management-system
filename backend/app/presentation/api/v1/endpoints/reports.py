"""Endpoint module Báo cáo ca."""

from datetime import datetime, timedelta, timezone
from app.domain.rules import ensure
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from app.domain.models import (
    Area,
    Assignment,
    DiningTable,
    PaymentRequest,
    ServiceTask,
    SessionTable,
    TableSession,
    now,
)
from app.infrastructure import repositories as repo
from app.application import services as svc
from app.infrastructure.db import transaction
from app.infrastructure.security import current_user

router = APIRouter(tags=["Báo cáo ca"])

VIETNAM = timezone(timedelta(hours=7))


def report_time(value):
    parsed = datetime.fromisoformat(value)
    # Existing clients send naive UTC; new clients may send an explicit offset.
    return (
        parsed.astimezone(timezone.utc).replace(tzinfo=None)
        if parsed.tzinfo is not None
        else parsed
    )


@router.get("/api/v1/reports/shift")
def report(
    start: str | None = None,
    end: str | None = None,
    area_id: int | None = None,
    u=Depends(current_user),
):
    svc.role(u, "WAITER", "CASHIER")
    try:
        current = now()
        local_midnight = (
            current.replace(tzinfo=timezone.utc)
            .astimezone(VIETNAM)
            .replace(hour=0, minute=0, second=0, microsecond=0)
        )
        a = (
            report_time(start)
            if start
            else local_midnight.astimezone(timezone.utc).replace(tzinfo=None)
        )
        b = report_time(end) if end else current
        ensure(
            a <= b,
            "Khoảng thời gian không hợp lệ.",
            422,
        )
    except (ValueError, OverflowError):
        raise HTTPException(422, "Thời điểm cần là ngày giờ ISO hợp lệ.")
    with transaction() as db:
        aids = (
            list(
                db.scalars(select(Assignment.area_id).where(Assignment.user_id == u.id))
            )
            if u.role_code == "WAITER"
            else [x.id for x in repo.rows(db, Area)]
        )
        if area_id is not None:
            ensure(area_id in aids, "Không có quyền khu vực.", 403)
            aids = [area_id]
        tids = {x.id for x in repo.rows(db, DiningTable) if x.area_id in aids}
        linked = {
            x.session_id for x in repo.rows(db, SessionTable) if x.table_id in tids
        }
        ss = [
            s
            for s in repo.rows(db, TableSession)
            if s.id in linked and a <= s.opened_at <= b and s.status != "MERGED"
        ]
        ids = {s.id for s in ss}
        tasks = [x for x in repo.rows(db, ServiceTask) if x.session_id in ids]
        ts = [x for x in repo.rows(db, DiningTable) if x.id in tids]
        payments = [
            p
            for p in repo.rows(db, PaymentRequest)
            if p.session_id in ids and p.status == "CONFIRMED"
        ]
        return {
            "start": a.isoformat() + "Z",
            "end": b.isoformat() + "Z",
            "session_count": len(ss),
            "guest_count": sum(s.guest_count for s in ss),
            "open_tasks": sum(t.status == "OPEN" for t in tasks),
            "confirmed_amount": str(sum((p.amount for p in payments), Decimal(0))),
            "table_status": {
                s: sum(t.status == s for t in ts)
                for s in ["EMPTY", "IN_SERVICE", "AWAITING_PAYMENT", "CLEANING"]
            },
            "sessions": [
                {
                    "id": s.id,
                    "guest_count": s.guest_count,
                    "status": s.status,
                    "opened_at": s.opened_at.isoformat() + "Z",
                    "tables": list(
                        db.scalars(
                            select(DiningTable.code)
                            .join(SessionTable)
                            .where(SessionTable.session_id == s.id)
                            .distinct()
                            .order_by(DiningTable.code)
                        )
                    ),
                    "total": str(svc.total(db, s.id)),
                    "confirmed_amount": str(
                        sum(
                            (p.amount for p in payments if p.session_id == s.id),
                            Decimal(0),
                        )
                    ),
                }
                for s in ss
            ],
            "definition": "Phiên không MERGED mở trong khoảng UTC, từng phiên tính một lần; trạng thái bàn là hiện tại. Tiền xác nhận của các phiên trong tập này, không phải doanh thu kế toán theo ngày thu.",
        }
