"""Entity của module tables."""

from .base import *


class DiningTable(Base):
    __tablename__ = "dining_tables"
    __table_args__ = (CheckConstraint("capacity > 0"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True)
    area_id: Mapped[int] = mapped_column(ForeignKey("areas.id"), index=True)
    capacity: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(24), default="EMPTY")
    version: Mapped[int] = mapped_column(default=1)


class TableSession(Base):
    __tablename__ = "table_sessions"
    __table_args__ = (CheckConstraint("guest_count > 0"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    assigned_to: Mapped[int] = mapped_column(ForeignKey("users.id"))
    opened_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    opened_at: Mapped[datetime] = mapped_column(default=now)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="ACTIVE")
    guest_count: Mapped[int] = mapped_column(Integer)
    note: Mapped[str] = mapped_column(Text, default="")
    merged_into: Mapped[int | None] = mapped_column(
        ForeignKey("table_sessions.id"), nullable=True
    )
    version: Mapped[int] = mapped_column(default=1)
    bill_revision: Mapped[int] = mapped_column(default=1)


class SessionTable(Base):
    __tablename__ = "session_tables"
    id: Mapped[int] = mapped_column(primary_key=True)
    table_id: Mapped[int] = mapped_column(ForeignKey("dining_tables.id"), index=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("table_sessions.id"), index=True)
    linked_at: Mapped[datetime] = mapped_column(default=now)
    released_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class Occupancy(Base):
    """Active table primary key enforces one active session; history is SessionTable."""

    __tablename__ = "active_occupancy"
    table_id: Mapped[int] = mapped_column(
        ForeignKey("dining_tables.id"), primary_key=True
    )
    session_id: Mapped[int] = mapped_column(ForeignKey("table_sessions.id"), index=True)
