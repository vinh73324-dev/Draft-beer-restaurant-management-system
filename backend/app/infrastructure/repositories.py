"""Small query helpers shared by services. No commits here."""

from sqlalchemy import select
from ..domain.models import *
from ..domain.rules import ensure


def get(db, model, id):
    obj = db.get(model, id)
    ensure(obj is not None, "Không tìm thấy dữ liệu.", 404)
    return obj


def rows(db, model, *conditions):
    return list(db.scalars(select(model).where(*conditions).order_by(model.id)))


def items(db, sid):
    return list(
        db.scalars(
            select(OrderItem)
            .join(CustomerOrder)
            .where(CustomerOrder.session_id == sid)
            .order_by(OrderItem.id)
        )
    )


def tables(db, sid):
    return list(
        db.scalars(
            select(DiningTable)
            .join(Occupancy)
            .where(Occupancy.session_id == sid)
            .order_by(DiningTable.id)
        )
    )


def payment(db, sid):
    return db.scalar(
        select(PaymentRequest)
        .where(PaymentRequest.session_id == sid)
        .order_by(PaymentRequest.id.desc())
    )
