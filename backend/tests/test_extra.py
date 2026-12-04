from .test_product import Flow
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.domain.models import *
from app.application import services as svc
import pytest


def test_unavailable_station_disables_menu_and_creates_incident(client):
    f = Flow(client)
    f.start()
    sid = f.open()
    oid = f.order(sid, (5,))
    f.send(sid, oid)
    i = f.s(sid)["items"][0]
    f.post(
        f"/items/{i['id']}/prepare",
        {**f.version(sid), "status": "UNAVAILABLE", "reason": "Hết lạc rang"},
        "bep",
    )
    assert not next(m for m in f.ws()["menu"] if m["id"] == 5)["available"]
    assert f.s(sid)["tasks"][0]["kind"] == "UNAVAILABLE"
    f.post(
        f"/items/{i['id']}/change",
        {**f.version(sid), "qty": 0, "reason": "Khách đồng ý hủy"},
    )
    assert f.s(sid)["items"][0]["status"] == "CANCELLED"


def test_merge_failure_rolls_back_every_table_and_order(client, monkeypatch):
    from app import main

    f = Flow(client)
    f.start()
    a = f.open(1)
    f.order(a, (1,))
    b = f.open(2)
    f.order(b, (5,))
    before = f.s(a)
    original = svc.tables.audit

    def fail(db, u, action, detail, sid=None):
        if action == "MERGE":
            raise RuntimeError("Injected failure after writes")
        original(db, u, action, detail, sid)

    monkeypatch.setattr(svc.tables, "audit", fail)
    with pytest.raises(RuntimeError):
        f.post(
            f"/sessions/{a}/merge",
            {
                **f.version(a),
                "target_session_id": b,
                "target_version": f.s(b)["version"],
            },
        )
    assert f.s(a)["items"] == before["items"]
    assert f.s(a)["tables"][0]["id"] == 1
    assert f.s(b)["guest_count"] == 4


def test_foreign_key_rejects_orphan_order(client):
    from sqlalchemy.exc import IntegrityError

    _, e = client
    with Session(e) as db:
        db.add(CustomerOrder(session_id=999, origin_session_id=999, created_by=1))
        with pytest.raises(IntegrityError):
            db.commit()


def test_clean_requires_shift_and_cashier_cannot_open(client):
    f = Flow(client)
    f.post("/tables/1/clean", {"expected_version": 1}, code=403)
    f.post(
        "/tables/1/open",
        {"expected_version": 1, "guest_count": 2},
        who="thungan",
        code=403,
    )
