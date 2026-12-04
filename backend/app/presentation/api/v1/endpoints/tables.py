"""Endpoint module Ca và bàn phục vụ."""

from fastapi import APIRouter, Depends, Header, Request
from app.application import services as svc
from app.infrastructure.security import current_user
from app.presentation import schemas as S
from app.presentation.api.dependencies import mutation

router = APIRouter(tags=["Ca và bàn phục vụ"])


@router.post("/api/v1/shifts/receive")
def receive(
    d: S.Receive, r: Request, u=Depends(current_user), idempotency_key: str = Header()
):
    return mutation(
        r, u, idempotency_key, d, lambda db: svc.shift_receive(db, u, d.area_id)
    )


@router.post("/api/v1/tables/{tid}/open")
def open_table(
    tid: int,
    d: S.Open,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(r, u, idempotency_key, d, lambda db: svc.open_table(db, u, tid, d))


@router.post("/api/v1/sessions/{sid}/transfer")
def transfer(
    sid: int,
    d: S.Transfer,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(r, u, idempotency_key, d, lambda db: svc.transfer(db, u, sid, d))


@router.post("/api/v1/sessions/{sid}/merge")
def merge(
    sid: int,
    d: S.Merge,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(r, u, idempotency_key, d, lambda db: svc.merge(db, u, sid, d))


@router.post("/api/v1/sessions/{sid}/close")
def close(
    sid: int,
    d: S.Close,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(
        r, u, idempotency_key, d, lambda db: svc.close_session(db, u, sid, d)
    )


@router.post("/api/v1/tables/{tid}/clean")
def clean(
    tid: int,
    d: S.Version,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(r, u, idempotency_key, d, lambda db: svc.clean_table(db, u, tid, d))
