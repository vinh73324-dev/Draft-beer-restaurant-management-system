"""Metadata chung và thời gian UTC cho các entity nghiệp vụ."""

from datetime import datetime, timezone
from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    DateTime,
    Text,
    Numeric,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def now():
    # DATETIME(0) is used by the group's MySQL design. Truncate before writing,
    # otherwise MySQL may round a freshly opened session into the next second.
    return datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)


class Base(DeclarativeBase):
    pass
