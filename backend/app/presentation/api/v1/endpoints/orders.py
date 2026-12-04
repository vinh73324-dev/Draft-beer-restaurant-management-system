"""Endpoint module Thực đơn và gọi món."""

from fastapi import APIRouter, Depends, Header, Request
from app.application import services as svc
from app.infrastructure.security import current_user
from app.presentation import schemas as S
from app.presentation.api.dependencies import mutation

router = APIRouter(tags=["Thực đơn và gọi món"])


@router.post("/api/v1/sessions/{sid}/orders")
def create_order(
    sid: int,
    d: S.CreateOrder,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(
        r, u, idempotency_key, d, lambda db: svc.create_order(db, u, sid, d)
    )


@router.post("/api/v1/orders/{oid}/send")
def send(
    oid: int,
    d: S.Version,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(r, u, idempotency_key, d, lambda db: svc.send_order(db, u, oid, d))


@router.post("/api/v1/items/{iid}/change")
def change(
    iid: int,
    d: S.Change,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(r, u, idempotency_key, d, lambda db: svc.change_item(db, u, iid, d))
