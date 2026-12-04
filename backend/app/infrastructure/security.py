import hashlib
import hmac
import secrets
from datetime import timedelta
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from .db import engine
from ..domain.models import Token, User, now

bearer = HTTPBearer(auto_error=False)


def password_hash(password: str, salt: str | None = None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.scrypt(
        password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1
    ).hex()
    return f"{salt}:{digest}"


def verify(password, encoded):
    return hmac.compare_digest(password_hash(password, encoded.split(":")[0]), encoded)


def login(username, password):
    from sqlalchemy import select

    with Session(engine) as db, db.begin():
        user = db.scalar(select(User).where(User.username == username))
        if not user or not user.is_active or not verify(password, user.password_hash):
            raise HTTPException(401, "Tên đăng nhập hoặc mật khẩu chưa đúng.")
        token = secrets.token_urlsafe(36)
        db.add(
            Token(
                digest=hashlib.sha256(token.encode()).hexdigest(),
                user_id=user.id,
                expires_at=now() + timedelta(hours=8),
            )
        )
        return {"access_token": token, "token_type": "bearer", "expires_in": 28800}


def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if not credentials:
        raise HTTPException(401, "Vui lòng đăng nhập.")
    with Session(engine) as db:
        token = db.get(
            Token, hashlib.sha256(credentials.credentials.encode()).hexdigest()
        )
        user = (
            db.get(User, token.user_id) if token and token.expires_at > now() else None
        )
        if not user or not user.is_active:
            raise HTTPException(401, "Phiên đăng nhập đã hết hạn.")
        db.expunge(user)
        return user


def waiter(user: User = Depends(current_user)):
    if user.role_code != "WAITER":
        raise HTTPException(403, "Thao tác này dành cho nhân viên phục vụ.")
    return user


def cashier(user: User = Depends(current_user)):
    if user.role_code != "CASHIER":
        raise HTTPException(403, "Chỉ thu ngân được xác nhận thu tiền.")
    return user
