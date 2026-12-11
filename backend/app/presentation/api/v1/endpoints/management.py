"""Quản lý danh mục hiện có; giữ nguyên chứng từ và giá món đã gọi."""

import hashlib
import json
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, Header, Request
from pydantic import Field, StringConstraints
from typing import Annotated
from sqlalchemy import delete, select

from app.application import services as svc
from app.domain.models import (
    Area,
    Assignment,
    DiningTable,
    Handover,
    MenuCategory,
    MenuItem,
    TableSession,
    Token,
    User,
)
from app.domain.rules import ensure, version
from app.infrastructure.db import transaction
from app.infrastructure.repositories import get
from app.infrastructure.security import current_user
from app.presentation.api.dependencies import mutation, user_view
from app.presentation.schemas import Input, Version

router = APIRouter(tags=["Quản lý"])
Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
]


def manager(u=Depends(current_user)):
    svc.role(u, "MANAGER")
    return u


def revision(data):
    return hashlib.sha256(
        json.dumps(data, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def menu_view(m):
    data = svc.serialize(m)
    return dict(data, revision=revision(data))


def staff_view(db, u):
    data = dict(
        user_view(u),
        is_active=u.is_active,
        area_ids=sorted(
            db.scalars(select(Assignment.area_id).where(Assignment.user_id == u.id))
        ),
    )
    return dict(data, revision=revision(data))


class MenuEdit(Input):
    expected_revision: str
    name: Name
    category_id: int = Field(gt=0)
    unit: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)
    ]
    price: Decimal = Field(ge=0, le=999999999999, decimal_places=0)
    station: Literal["KITCHEN", "BAR"]
    available: bool


class TableEdit(Version):
    code: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)
    ]
    area_id: int = Field(gt=0)
    capacity: int = Field(ge=1, le=100)


class StaffEdit(Input):
    expected_revision: str
    name: Name
    role_code: Literal["WAITER", "CASHIER", "KITCHEN", "BAR", "MANAGER"]
    is_active: bool
    area_ids: list[int] = Field(max_length=100)


@router.get("/api/v1/management")
def catalog(u=Depends(manager)):
    with transaction() as db:
        return {
            "menu": [
                menu_view(m) for m in db.scalars(select(MenuItem).order_by(MenuItem.id))
            ],
            "categories": [svc.serialize(c) for c in db.scalars(select(MenuCategory))],
            "tables": [
                svc.serialize(t)
                for t in db.scalars(select(DiningTable).order_by(DiningTable.code))
            ],
            "areas": [svc.serialize(a) for a in db.scalars(select(Area))],
            "staff": [
                staff_view(db, x) for x in db.scalars(select(User).order_by(User.id))
            ],
        }


@router.post("/api/v1/management/menu/{mid}")
def edit_menu(
    mid: int,
    d: MenuEdit,
    r: Request,
    u=Depends(manager),
    idempotency_key: str = Header(),
):
    def save(db):
        m = get(db, MenuItem, mid)
        ensure(
            menu_view(m)["revision"] == d.expected_revision,
            "Món vừa thay đổi. Tải lại danh mục trước khi lưu.",
        )
        get(db, MenuCategory, d.category_id)
        for key, value in d.model_dump(exclude={"expected_revision"}).items():
            setattr(m, key, value)
        svc.audit(db, u, "MENU_UPDATE", f"Cập nhật thực đơn: {m.name}")
        db.flush()
        return menu_view(m)

    return mutation(r, u, idempotency_key, d, save)


@router.post("/api/v1/management/tables/{tid}")
def edit_table(
    tid: int,
    d: TableEdit,
    r: Request,
    u=Depends(manager),
    idempotency_key: str = Header(),
):
    def save(db):
        t = get(db, DiningTable, tid)
        version(t, d.expected_version)
        ensure(t.status == "EMPTY", "Chỉ chỉnh thông tin khi bàn đã trống.")
        get(db, Area, d.area_id)
        for key, value in d.model_dump(exclude={"expected_version"}).items():
            setattr(t, key, value)
        t.version += 1
        svc.audit(db, u, "TABLE_UPDATE", f"Cập nhật bàn {t.code}")
        db.flush()
        return svc.serialize(t)

    return mutation(r, u, idempotency_key, d, save)


@router.post("/api/v1/management/staff/{uid}")
def edit_staff(
    uid: int,
    d: StaffEdit,
    r: Request,
    u=Depends(manager),
    idempotency_key: str = Header(),
):
    def save(db):
        target = get(db, User, uid)
        ensure(
            staff_view(db, target)["revision"] == d.expected_revision,
            "Nhân viên vừa thay đổi. Tải lại trước khi lưu.",
        )
        access_changed = (
            target.role_code != d.role_code
            or target.is_active != d.is_active
            or set(staff_view(db, target)["area_ids"]) != set(d.area_ids)
        )
        ensure(
            uid != u.id or not access_changed,
            "Không thể tự đổi quyền hoặc khóa tài khoản đang sử dụng.",
        )
        if access_changed:
            ensure(
                db.scalar(
                    select(Handover.id)
                    .where(
                        Handover.status == "PENDING",
                        (Handover.from_user == uid) | (Handover.to_user == uid),
                    )
                    .limit(1)
                )
                is None,
                "Nhân viên còn phiếu bàn giao chờ xử lý.",
            )
            ensure(
                svc.current_shift(db, target) is None,
                "Nhân viên cần bàn giao và kết thúc ca trước khi đổi quyền.",
            )
            ensure(
                db.scalar(
                    select(TableSession.id)
                    .where(
                        TableSession.assigned_to == uid, TableSession.status == "ACTIVE"
                    )
                    .limit(1)
                )
                is None,
                "Nhân viên còn bàn đang phục vụ.",
            )
        areas = sorted(set(d.area_ids))
        ensure(
            d.role_code == "WAITER" or not areas,
            "Chỉ nhân viên phục vụ nhận phân công khu vực.",
            422,
        )
        ensure(
            d.role_code != "WAITER" or not d.is_active or bool(areas),
            "Nhân viên phục vụ cần ít nhất một khu vực.",
            422,
        )
        for aid in areas:
            get(db, Area, aid)
        target.name, target.role_code, target.is_active = (
            d.name,
            d.role_code,
            d.is_active,
        )
        db.execute(delete(Assignment).where(Assignment.user_id == uid))
        db.add_all([Assignment(user_id=uid, area_id=aid) for aid in areas])
        if access_changed:
            db.execute(delete(Token).where(Token.user_id == uid))
        svc.audit(
            db,
            u,
            "STAFF_UPDATE",
            f"Cập nhật nhân viên {target.username}: {d.role_code}",
        )
        db.flush()
        return staff_view(db, target)

    return mutation(r, u, idempotency_key, d, save)
