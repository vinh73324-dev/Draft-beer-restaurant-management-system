"""Entity của module incidents."""

from .base import *


class ServiceTask(Base):
    __tablename__ = "service_tasks"
    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("table_sessions.id"), index=True)
    item_id: Mapped[int | None] = mapped_column(
        ForeignKey("order_items.id"), nullable=True
    )
    kind: Mapped[str] = mapped_column(String(24))
    description: Mapped[str] = mapped_column(String(500))
    affected_qty: Mapped[int] = mapped_column(default=1)
    status: Mapped[str] = mapped_column(String(20), default="OPEN")
    resolution: Mapped[str] = mapped_column(String(500), default="")
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    resolved_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(default=now)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
