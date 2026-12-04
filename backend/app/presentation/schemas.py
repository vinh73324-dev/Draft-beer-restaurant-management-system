from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Login(Input):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=256)


class Version(Input):
    expected_version: int = Field(ge=1)


class Open(Version):
    guest_count: int = Field(ge=1, le=100)
    note: str = Field(default="", max_length=500)


class Transfer(Version):
    target_table_id: int = Field(gt=0)
    target_version: int = Field(ge=1)


class Merge(Version):
    target_session_id: int = Field(gt=0)
    target_version: int = Field(ge=1)


class Receive(Input):
    area_id: int = Field(gt=0)


class Line(Input):
    menu_item_id: int = Field(gt=0)
    qty: int = Field(ge=1, le=100)
    note: str = Field(default="", max_length=500)


class CreateOrder(Version):
    items: list[Line] = Field(min_length=1, max_length=100)


class Change(Version):
    qty: int = Field(ge=0, le=100)
    reason: str = Field(min_length=3, max_length=500)


class Station(Version):
    status: Literal[
        "PREPARING", "READY", "UNAVAILABLE", "APPROVE_CHANGE", "REJECT_CHANGE"
    ]
    reason: str = Field(default="", max_length=500)


class Task(Version):
    item_id: int | None = None
    kind: Literal["SUPPORT", "MISSING", "WRONG_ITEM", "LATE", "UNAVAILABLE"]
    description: str = Field(min_length=3, max_length=500)
    affected_qty: int = Field(default=1, ge=1, le=100)


class Resolve(Version):
    resolution: str = Field(min_length=3, max_length=500)


class Reason(Version):
    reason: str = Field(min_length=3, max_length=500)


class Review(Version):
    approve: bool
    amount: Decimal = Field(default=Decimal(0), ge=0, max_digits=12, decimal_places=0)
    method: str = Field(default="", max_length=30)
    reference: str = Field(default="", max_length=100)
    reason: str = Field(default="", max_length=500)


class Close(Version):
    guests_left: bool


class Handover(Input):
    recipient_id: int = Field(gt=0)
    note: str = Field(min_length=3, max_length=1000)
