import os
from contextlib import contextmanager
from sqlalchemy import create_engine, event, select, text
from sqlalchemy.orm import Session
from ..domain.models import Base, MutationLock

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./restaurant.db")
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args=(
        {"check_same_thread": False, "timeout": 20}
        if DATABASE_URL.startswith("sqlite")
        else {}
    ),
)
if engine.dialect.name == "sqlite":

    @event.listens_for(engine, "connect")
    def configure_sqlite(conn, record):
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA busy_timeout=20000")


@contextmanager
def transaction():
    """Serialize table mutations for the MVP. MySQL locks one dedicated row.
    The lock covers gateway calls using this SAME Session, so rollback is atomic.
    SQLite uses BEGIN IMMEDIATE for local demo/tests, never claims MySQL coverage.
    """
    with Session(engine, expire_on_commit=False) as db:
        try:
            if engine.dialect.name == "sqlite":
                db.execute(text("BEGIN IMMEDIATE"))
            else:
                db.execute(
                    select(MutationLock).where(MutationLock.id == 1).with_for_update()
                ).scalar_one()
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise


def initialize():
    Base.metadata.create_all(engine)
    with Session(engine) as db, db.begin():
        if not db.get(MutationLock, 1):
            db.add(MutationLock(id=1))
