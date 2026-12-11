"""Explicit seed for a NEW, separate demo database. No schema reset."""

import sys, os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.domain.models import *
from app.infrastructure.db import engine
from app.infrastructure.security import password_hash


def seed(db):
    if db.scalar(select(User.id).limit(1)):
        return False
    password = os.environ.get("DEMO_PASSWORD")
    if not password or len(password) < 10:
        raise ValueError("Đặt DEMO_PASSWORD ít nhất 10 ký tự trước khi seed.")
    for id, username, name, role in [
        (1, "tuyen", "Tuyến", "WAITER"),
        (2, "vinh", "Vinh", "WAITER"),
        (3, "qanh", "QAnh", "WAITER"),
        (4, "thungan", "Thu ngân", "CASHIER"),
        (5, "bep", "Bếp", "KITCHEN"),
        (6, "quay", "Quầy bia", "BAR"),
        (7, "quanly", "Quản lý", "MANAGER"),
    ]:
        db.add(
            User(
                id=id,
                username=username,
                name=name,
                role_code=role,
                password_hash=password_hash(password),
            )
        )
    db.add_all(
        [
            Area(id=1, name="Sân vườn"),
            Area(id=2, name="Trong nhà"),
            Area(id=3, name="Tầng 2"),
        ]
    )
    db.flush()
    for u in [1, 2, 3]:
        for a in [1, 2, 3]:
            db.add(Assignment(user_id=u, area_id=a))
    for i in range(1, 19):
        db.add(
            DiningTable(
                id=i,
                code=f"B{i:02}",
                area_id=(i - 1) // 6 + 1,
                capacity=8 if i % 3 == 0 else 6,
            )
        )
    for id, name in [
        (1, "Bia & đồ uống"),
        (2, "Món nhắm"),
        (3, "Món nóng"),
        (4, "Rau & ăn kèm"),
    ]:
        db.add(MenuCategory(id=id, name=name))
    db.flush()
    menu = [
        ("Bia hơi Hà Nội", 1, 15000, "cốc", "BAR"),
        ("Bia tươi 1 lít", 1, 45000, "lít", "BAR"),
        ("Nước suối", 1, 12000, "chai", "BAR"),
        ("Trà chanh", 1, 20000, "cốc", "BAR"),
        ("Lạc rang", 2, 25000, "đĩa", "KITCHEN"),
        ("Nem chua rán", 2, 60000, "đĩa", "KITCHEN"),
        ("Khoai tây chiên", 2, 50000, "đĩa", "KITCHEN"),
        ("Đậu lướt ván", 2, 45000, "đĩa", "KITCHEN"),
        ("Bò xào cần tỏi", 3, 125000, "đĩa", "KITCHEN"),
        ("Sườn nướng", 3, 145000, "đĩa", "KITCHEN"),
        ("Gà rang muối", 3, 185000, "đĩa", "KITCHEN"),
        ("Mực chiên giòn", 3, 165000, "đĩa", "KITCHEN"),
        ("Rau muống xào", 4, 45000, "đĩa", "KITCHEN"),
        ("Dưa chuột chẻ", 4, 25000, "đĩa", "KITCHEN"),
        ("Cơm rang dưa bò", 4, 75000, "đĩa", "KITCHEN"),
        ("Lẩu riêu cua", 3, 350000, "nồi", "KITCHEN"),
    ]
    for i, (name, cat, price, unit, station) in enumerate(menu, 1):
        db.add(
            MenuItem(
                id=i,
                name=name,
                category_id=cat,
                price=price,
                unit=unit,
                station=station,
                available=i != 12,
            )
        )
    return True


if __name__ == "__main__":
    with Session(engine) as db, db.begin():
        changed = seed(db)
    print(
        "Đã tạo dữ liệu demo giả định."
        if changed
        else "Database đã có tài khoản; không ghi đè."
    )
