"""Endpoint module Tạm tính và thu ngân."""

from fastapi import APIRouter, Depends, Header, Request
from app.application import services as svc
from app.infrastructure.security import current_user
from app.presentation import schemas as S
from app.presentation.api.dependencies import mutation

router = APIRouter(tags=["Tạm tính và thu ngân"])


@router.post("/api/v1/sessions/{sid}/payment-request")
def request_pay(
    sid: int,
    d: S.Version,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(
        r, u, idempotency_key, d, lambda db: svc.request_payment(db, u, sid, d)
    )


@router.post("/api/v1/sessions/{sid}/cancel-payment")
def cancel_pay(
    sid: int,
    d: S.Reason,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(
        r, u, idempotency_key, d, lambda db: svc.cancel_payment(db, u, sid, d)
    )


@router.post("/api/v1/payments/{pid}/review")
def review(
    pid: int,
    d: S.Review,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(
        r, u, idempotency_key, d, lambda db: svc.review_payment(db, u, pid, d)
    )
