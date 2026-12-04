"""Endpoint module Phục vụ và sự cố."""

from fastapi import APIRouter, Depends, Header, Request
from app.application import services as svc
from app.infrastructure.security import current_user
from app.presentation import schemas as S
from app.presentation.api.dependencies import mutation

router = APIRouter(tags=["Phục vụ và sự cố"])


@router.post("/api/v1/items/{iid}/prepare")
def prepare(
    iid: int,
    d: S.Station,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(
        r, u, idempotency_key, d, lambda db: svc.station_item(db, u, iid, d)
    )


@router.post("/api/v1/items/{iid}/serve")
def serve(
    iid: int,
    d: S.Version,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(r, u, idempotency_key, d, lambda db: svc.serve(db, u, iid, d))


@router.post("/api/v1/sessions/{sid}/tasks")
def task(
    sid: int,
    d: S.Task,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(r, u, idempotency_key, d, lambda db: svc.task_create(db, u, sid, d))


@router.post("/api/v1/tasks/{tid}/resolve")
def resolve(
    tid: int,
    d: S.Resolve,
    r: Request,
    u=Depends(current_user),
    idempotency_key: str = Header(),
):
    return mutation(
        r, u, idempotency_key, d, lambda db: svc.task_resolve(db, u, tid, d)
    )
