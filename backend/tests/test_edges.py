from .test_product import Flow
from sqlalchemy.orm import Session
from sqlalchemy import select
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import uuid
from app.domain.models import Token, now, Handover, PaymentRequest


def test_expired_token_is_rejected(client):
    f = Flow(client)
    f.login()
    with Session(f.engine) as db, db.begin():
        for t in db.scalars(select(Token)):
            t.expires_at = now() - timedelta(seconds=1)
    assert f.get().status_code == 401


def test_concurrent_handover_accept_has_one_effect(client):
    f = Flow(client)
    f.start()
    sid = f.open()
    f.order(sid, (1,))
    f.login("vinh")
    h = f.post("/handovers", {"recipient_id": 2, "note": "Bàn còn món chưa gửi"})

    def accept(_):
        return f.c.post(
            f"/api/v1/handovers/{h['id']}/accept",
            json={},
            headers={
                "Authorization": "Bearer " + f.tokens["vinh"],
                "Idempotency-Key": str(uuid.uuid4()),
            },
        ).status_code

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(accept, range(2))) == [200, 409]
    assert f.s(sid, "vinh")["assigned_to"] == 2
    with Session(f.engine) as db:
        assert db.get(Handover, h["id"]).status == "ACCEPTED"


def test_confirm_replay_is_one_payment_and_old_version_conflicts(client):
    f = Flow(client)
    sid = f.full()
    p = f.pay(sid)
    key = str(uuid.uuid4())
    req = {
        **f.version(sid),
        "approve": True,
        "amount": f.s(sid)["total"],
        "method": "CASH",
    }
    a = f.post(f"/payments/{p['id']}/review", req, "thungan", key=key)
    assert f.post(f"/payments/{p['id']}/review", req, "thungan", key=key) == a
    f.post(f"/payments/{p['id']}/review", req, "thungan", code=409)
    with Session(f.engine) as db:
        assert (
            len(
                list(
                    db.scalars(
                        select(PaymentRequest).where(PaymentRequest.session_id == sid)
                    )
                )
            )
            == 1
        )
