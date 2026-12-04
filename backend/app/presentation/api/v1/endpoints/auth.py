"""Endpoint module Tài khoản."""

import hashlib
from fastapi import APIRouter, Depends
from sqlalchemy import delete
from app.domain.models import Token
from app.infrastructure.db import transaction
from app.infrastructure.security import current_user, login, bearer
from app.presentation import schemas as S
from app.presentation.api.dependencies import user_view

router = APIRouter(tags=["Tài khoản"])


@router.post("/api/v1/auth/login")
def auth(d: S.Login):
    return login(d.username, d.password)


@router.get("/api/v1/auth/me")
def me(u=Depends(current_user)):
    return user_view(u)


@router.post("/api/v1/auth/logout")
def logout(u=Depends(current_user), credentials=Depends(bearer)):
    with transaction() as db:
        db.execute(
            delete(Token).where(
                Token.digest
                == hashlib.sha256(credentials.credentials.encode()).hexdigest()
            )
        )
    return {"ok": True}
