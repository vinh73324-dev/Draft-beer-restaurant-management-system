"""Tạo tài khoản quản lý cho database hiện có, không đổi tài khoản cũ."""

import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sqlalchemy import select
from app.domain.models import User
from app.infrastructure.db import transaction
from app.infrastructure.security import password_hash


def main():
    username = input("Tên đăng nhập quản lý mới: ").strip()
    name = input("Tên hiển thị: ").strip()
    if not username or len(username) > 80 or not name or len(name) > 120:
        raise SystemExit("Tên đăng nhập và tên hiển thị chưa hợp lệ.")
    password = getpass.getpass("Mật khẩu (ít nhất 10 ký tự): ")
    if len(password) < 10 or password != getpass.getpass("Nhập lại mật khẩu: "):
        raise SystemExit("Mật khẩu ngắn hoặc xác nhận chưa khớp.")
    with transaction() as db:
        if db.scalar(select(User.id).where(User.username == username)):
            raise SystemExit(
                "Tài khoản đã tồn tại; không thay đổi quyền hoặc mật khẩu cũ."
            )
        db.add(
            User(
                username=username,
                name=name,
                role_code="MANAGER",
                password_hash=password_hash(password),
            )
        )
    print("Đã tạo quản lý. Đăng nhập bằng tài khoản vừa tạo.")


if __name__ == "__main__":
    main()
