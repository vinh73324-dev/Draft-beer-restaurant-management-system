import os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient
from app.domain.models import Base, MutationLock
from app.infrastructure import db, security
from app import main
from scripts.seed import seed


@pytest.fixture
def client(tmp_path, monkeypatch):
    url = os.getenv("MYSQL_TEST_URL") or "sqlite:///" + str(tmp_path / "test.db")
    if url.startswith("mysql"):
        assert "/pttkht_test" in url, "Only dedicated test database is allowed"
    e = create_engine(
        url,
        connect_args=(
            {"check_same_thread": False, "timeout": 20}
            if url.startswith("sqlite")
            else {}
        ),
        pool_pre_ping=True,
    )
    if url.startswith("sqlite"):

        @event.listens_for(e, "connect")
        def fk(conn, record):
            conn.execute("PRAGMA foreign_keys=ON")

    if url.startswith("mysql"):
        Base.metadata.drop_all(e)
    Base.metadata.create_all(e)
    monkeypatch.setenv("DEMO_PASSWORD", "TestDemo@2026")
    with Session(e) as s, s.begin():
        seed(s)
        s.add(MutationLock(id=1))
    monkeypatch.setattr(db, "engine", e)
    monkeypatch.setattr(security, "engine", e)
    with TestClient(main.app) as c:
        yield c, e
    e.dispose()
