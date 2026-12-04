"""Endpoint module Bàn giao ca."""

from fastapi import APIRouter, Depends, Header, Request
from app.application import services as svc
from app.infrastructure.security import current_user
from app.presentation import schemas as S
from app.presentation.api.dependencies import mutation

router = APIRouter(tags=["Bàn giao ca"])


@router.post("/api/v1/handovers")
def handover(
    d: S.Handover, r: Request, u=Depends(current_user), idempotency_key: str = Header()
):
    return mutation(r, u, idempotency_key, d, lambda db: svc.handover_create(db, u, d))


@router.post("/api/v1/handovers/{hid}/accept")
def accept(
    hid: int, r: Request, u=Depends(current_user), idempotency_key: str = Header()
):
    return mutation(
        r, u, idempotency_key, None, lambda db: svc.handover_accept(db, u, hid, None)
    )


@router.post("/api/v1/handovers/{hid}/cancel")
def cancel_handover(
    hid: int, r: Request, u=Depends(current_user), idempotency_key: str = Header()
):
    return mutation(
        r, u, idempotency_key, None, lambda db: svc.handover_cancel(db, u, hid)
    )
