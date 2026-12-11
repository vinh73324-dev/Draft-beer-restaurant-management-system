"""Endpoint module Báo cáo ca."""

from datetime import datetime, timedelta, timezone
from app.domain.rules import ensure
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from app.domain.models import (
    Area,
    Assignment,
    CustomerOrder,
    DiningTable,
    PaymentRequest,
    OrderItem,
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
    svc.role(u, "WAITER", "CASHIER", "MANAGER")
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
        ts = list(db.scalars(select(DiningTable).where(DiningTable.area_id.in_(aids))))
        linked = select(SessionTable.session_id).where(
            SessionTable.table_id.in_([t.id for t in ts])
        )
        ss = list(
            db.scalars(
                select(TableSession)
                .where(
                    TableSession.id.in_(linked),
                    TableSession.opened_at >= a,
                    TableSession.opened_at <= b,
                    TableSession.status != "MERGED",
                )
                .order_by(TableSession.id)
            )
        )
        ids = [s.id for s in ss]
        # Aggregate once for the selected sessions, rather than querying each row.
        amounts = dict(
            db.execute(
                select(
                    CustomerOrder.session_id,
                    func.sum(OrderItem.unit_price * OrderItem.qty),
                )
                .join(OrderItem, OrderItem.order_id == CustomerOrder.id)
                .where(
                    CustomerOrder.session_id.in_(ids), OrderItem.status != "CANCELLED"
                )
                .group_by(CustomerOrder.session_id)
            ).all()
        )
        payments = dict(
            db.execute(
                select(PaymentRequest.session_id, func.sum(PaymentRequest.amount))
                .where(
                    PaymentRequest.session_id.in_(ids),
                    PaymentRequest.status == "CONFIRMED",
                )
                .group_by(PaymentRequest.session_id)
            ).all()
        )
        open_tasks = db.scalar(
            select(func.count(ServiceTask.id)).where(
                ServiceTask.session_id.in_(ids), ServiceTask.status == "OPEN"
            )
        )
        table_codes = {}
        for session_id, code in db.execute(
            select(SessionTable.session_id, DiningTable.code)
            .join(DiningTable, DiningTable.id == SessionTable.table_id)
            .where(SessionTable.session_id.in_(ids))
            .distinct()
            .order_by(DiningTable.code)
        ):
            table_codes.setdefault(session_id, []).append(code)
        return {
            "start": a.isoformat() + "Z",
            "end": b.isoformat() + "Z",
            "session_count": len(ss),
            "guest_count": sum(s.guest_count for s in ss),
            "open_tasks": open_tasks,
            "confirmed_amount": str(sum(payments.values(), Decimal(0))),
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
                    "tables": table_codes.get(s.id, []),
                    "total": str(amounts.get(s.id, Decimal(0))),
                    "confirmed_amount": str(payments.get(s.id, Decimal(0))),
                }
                for s in ss
            ],
            "definition": "Mỗi lượt khách mở trong khoảng đã chọn được tính một lần, bỏ lượt nguồn đã gộp. Trạng thái bàn là hiện tại. Tiền đã xác nhận thuộc các lượt khách này, không phải doanh thu theo thời điểm thu tiền.",
        }
