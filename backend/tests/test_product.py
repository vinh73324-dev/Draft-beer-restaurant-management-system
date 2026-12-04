import uuid, json
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.domain.models import *


class Flow:
    def __init__(self, client):
        self.c, self.engine = client
        self.tokens = {}

    def login(self, name="tuyen", password="TestDemo@2026"):
        r = self.c.post(
            "/api/v1/auth/login", json={"username": name, "password": password}
        )
        assert r.status_code == 200, r.text
        self.tokens[name] = r.json()["access_token"]
        return r

    def get(self, path="/workspace", who="tuyen"):
        if who not in self.tokens:
            self.login(who)
        return self.c.get(
            "/api/v1" + path, headers={"Authorization": "Bearer " + self.tokens[who]}
        )

    def post(self, path, data={}, who="tuyen", key=None, code=200):
        if who not in self.tokens:
            self.login(who)
        r = self.c.post(
            "/api/v1" + path,
            json=data,
            headers={
                "Authorization": "Bearer " + self.tokens[who],
                "Idempotency-Key": key or str(uuid.uuid4()),
            },
        )
        assert r.status_code == code, r.text
        return r.json()

    def ws(self, who="tuyen"):
        return self.get(who=who).json()

    def s(self, sid, who="tuyen"):
        return next(s for s in self.ws(who)["sessions"] if s["id"] == sid)

    def start(self, who="tuyen"):
        self.post("/shifts/receive", {"area_id": 1}, who)

    def open(self, tid=1, who="tuyen"):
        t = next(t for t in self.ws(who)["tables"] if t["id"] == tid)
        return self.post(
            f"/tables/{tid}/open",
            {
                "expected_version": t["version"],
                "guest_count": 4,
                "note": "Thêm cốc và đá",
            },
            who,
        )["id"]

    def version(self, sid, who="tuyen"):
        return {"expected_version": self.s(sid, who)["version"]}

    def order(self, sid, ids=(1, 5), who="tuyen"):
        return self.post(
            f"/sessions/{sid}/orders",
            {
                **self.version(sid, who),
                "items": [
                    {"menu_item_id": m, "qty": 2, "note": "Ít cay" if m == 5 else ""}
                    for m in ids
                ],
            },
            who,
        )["order_id"]

    def send(self, sid, oid, who="tuyen"):
        return self.post(f"/orders/{oid}/send", self.version(sid, who), who)

    def ready(self, sid):
        for i in self.s(sid)["items"]:
            if i["status"] != "SENT":
                continue
            who = "quay" if i["station"] == "BAR" else "bep"
            for st in ["PREPARING", "READY"]:
                self.post(
                    f"/items/{i['id']}/prepare",
                    {**self.version(sid), "status": st},
                    who,
                )

    def served(self, sid):
        for i in self.s(sid)["items"]:
            if i["status"] == "READY":
                self.post(f"/items/{i['id']}/serve", self.version(sid))

    def full(self):
        self.start()
        sid = self.open()
        oid = self.order(sid)
        self.send(sid, oid)
        self.ready(sid)
        self.served(sid)
        return sid

    def pay(self, sid):
        return self.post(f"/sessions/{sid}/payment-request", self.version(sid))


def test_login_logout_missing_and_locked(client):
    f = Flow(client)
    assert f.c.get("/api/v1/workspace").status_code == 401
    assert (
        f.c.post(
            "/api/v1/auth/login", json={"username": "tuyen", "password": "wrong"}
        ).status_code
        == 401
    )
    f.login()
    f.post("/auth/logout")
    assert f.get().status_code == 401
    with Session(f.engine) as db, db.begin():
        db.get(User, 1).is_active = False
    assert (
        f.c.post(
            "/api/v1/auth/login",
            json={"username": "tuyen", "password": "TestDemo@2026"},
        ).status_code
        == 401
    )


def test_open_requires_shift_and_area(client):
    f = Flow(client)
    f.post("/tables/1/open", {"expected_version": 1, "guest_count": 2}, code=403)
    f.start()
    with Session(f.engine) as db, db.begin():
        db.delete(db.get(Assignment, (1, 2)))
    f.post("/tables/7/open", {"expected_version": 1, "guest_count": 2}, code=403)


@pytest.mark.parametrize("count", [0, -1, 7, 101])
def test_capacity_validation(client, count):
    f = Flow(client)
    f.start()
    f.post("/tables/1/open", {"expected_version": 1, "guest_count": count}, code=422)


def test_concurrent_open_and_idempotency(client):
    f = Flow(client)
    f.start()
    body = {"expected_version": 1, "guest_count": 4}
    f.login()

    def go(_):
        return f.c.post(
            "/api/v1/tables/1/open",
            json=body,
            headers={
                "Authorization": "Bearer " + f.tokens["tuyen"],
                "Idempotency-Key": str(uuid.uuid4()),
            },
        ).status_code

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(go, range(2))) == [200, 409]
    assert len(f.ws()["sessions"]) == 1


def test_idempotent_replay_and_payload_conflict(client):
    f = Flow(client)
    f.start()
    key = str(uuid.uuid4())
    body = {"expected_version": 1, "guest_count": 4}
    a = f.post("/tables/1/open", body, key=key)
    b = f.post("/tables/1/open", body, key=key)
    assert a == b
    f.post("/tables/1/open", {**body, "guest_count": 3}, key=key, code=409)


def test_order_price_snapshot_and_extra_round(client):
    f = Flow(client)
    f.start()
    sid = f.open()
    f.order(sid, (1,))
    with Session(f.engine) as db, db.begin():
        db.get(MenuItem, 1).price = 99999
    f.order(sid, (1,))
    s = f.s(sid)
    assert [i["unit_price"] for i in s["items"]] == ["15000", "99999"]
    assert len(s["orders"]) == 2
    assert Decimal(s["total"]) == 229998


def test_unavailable_and_wrong_owner(client):
    f = Flow(client)
    f.start()
    sid = f.open()
    f.order(sid, (5,))
    f.start("vinh")
    f.post(
        f"/sessions/{sid}/orders",
        {**f.version(sid), "items": [{"menu_item_id": 1, "qty": 1}]},
        "vinh",
        code=403,
    )
    f.post(
        f"/sessions/{sid}/orders",
        {**f.version(sid), "items": [{"menu_item_id": 12, "qty": 1}]},
        code=409,
    )


def test_send_idempotent_no_duplicate(client):
    f = Flow(client)
    f.start()
    sid = f.open()
    oid = f.order(sid)
    v = f.version(sid)
    key = str(uuid.uuid4())
    a = f.post(f"/orders/{oid}/send", v, key=key)
    assert f.post(f"/orders/{oid}/send", v, key=key) == a
    assert len(f.s(sid)["items"]) == 2


def test_send_rechecks_availability_and_rolls_back(client):
    f = Flow(client)
    f.start()
    sid = f.open()
    oid = f.order(sid)
    with Session(f.engine) as db, db.begin():
        db.get(MenuItem, 5).available = False
    f.post(f"/orders/{oid}/send", f.version(sid), code=409)
    assert all(i["status"] == "DRAFT" for i in f.s(sid)["items"])


def test_station_and_waiter_permissions(client):
    f = Flow(client)
    f.start()
    sid = f.open()
    oid = f.order(sid)
    f.send(sid, oid)
    i = f.s(sid)["items"][0]
    f.post(
        f"/items/{i['id']}/prepare", {**f.version(sid), "status": "PREPARING"}, code=403
    )
    f.post(
        f"/items/{i['id']}/prepare",
        {**f.version(sid), "status": "PREPARING"},
        "bep",
        code=403,
    )
    f.post(f"/items/{i['id']}/serve", f.version(sid), code=409)


def test_change_preparing_requires_station_approval(client):
    f = Flow(client)
    f.start()
    sid = f.open()
    oid = f.order(sid, (1,))
    f.send(sid, oid)
    i = f.s(sid)["items"][0]
    f.post(
        f"/items/{i['id']}/prepare", {**f.version(sid), "status": "PREPARING"}, "quay"
    )
    f.post(
        f"/items/{i['id']}/change",
        {**f.version(sid), "qty": 0, "reason": "Khách yêu cầu hủy"},
    )
    assert f.s(sid)["items"][0]["status"] == "PREPARING"
    f.post(
        f"/items/{i['id']}/prepare",
        {**f.version(sid), "status": "APPROVE_CHANGE"},
        "quay",
    )
    assert f.s(sid)["items"][0]["status"] == "CANCELLED"


def test_cannot_delete_served(client):
    f = Flow(client)
    sid = f.full()
    i = f.s(sid)["items"][0]
    f.post(
        f"/items/{i['id']}/change",
        {**f.version(sid), "qty": 0, "reason": "Khách yêu cầu"},
        code=409,
    )


def test_tasks_and_unfinished_block_payment(client):
    f = Flow(client)
    f.start()
    sid = f.open()
    f.order(sid)
    f.pay(sid) if False else None
    f.post(f"/sessions/{sid}/payment-request", f.version(sid), code=409)


def test_task_resolution_and_care_history(client):
    f = Flow(client)
    sid = f.full()
    f.post(
        f"/sessions/{sid}/tasks",
        {**f.version(sid), "kind": "SUPPORT", "description": "Thêm cốc và đá"},
    )
    f.post(f"/sessions/{sid}/payment-request", f.version(sid), code=409)
    t = f.s(sid)["tasks"][0]
    f.post(
        f"/tasks/{t['id']}/resolve",
        {**f.version(sid), "resolution": "Đã mang đủ cốc và đá"},
    )
    assert f.s(sid)["tasks"][0]["resolved_by"] == 1
    f.pay(sid)


def test_payment_roles_reject_retry_confirm_close_clean(client):
    f = Flow(client)
    sid = f.full()
    f.pay(sid)
    p = f.s(sid)["payment"]
    data = {**f.version(sid), "approve": True, "amount": p["amount"], "method": "CASH"}
    f.post(f"/payments/{p['id']}/review", data, code=403)
    f.post(
        f"/payments/{p['id']}/review",
        {**f.version(sid), "approve": False, "reason": "Đối chiếu lại tiền nhận"},
        "thungan",
    )
    f.pay(sid)
    p = f.s(sid)["payment"]
    f.post(
        f"/payments/{p['id']}/review",
        {**f.version(sid), "approve": True, "amount": p["amount"], "method": "CASH"},
        "thungan",
    )
    f.post(f"/sessions/{sid}/close", {**f.version(sid), "guests_left": True})
    ws = f.ws()
    assert ws["tables"][0]["status"] == "CLEANING"
    f.post("/tables/1/clean", {"expected_version": ws["tables"][0]["version"]})
    assert f.ws()["tables"][0]["status"] == "EMPTY"


def test_payment_wrong_amount_and_bill_revision(client):
    f = Flow(client)
    sid = f.full()
    f.pay(sid)
    p = f.s(sid)["payment"]
    f.post(
        f"/payments/{p['id']}/review",
        {**f.version(sid), "approve": True, "amount": 1, "method": "CASH"},
        "thungan",
        code=422,
    )
    with Session(f.engine) as db, db.begin():
        db.get(TableSession, sid).bill_revision += 1
    f.post(
        f"/payments/{p['id']}/review",
        {**f.version(sid), "approve": True, "amount": p["amount"], "method": "CASH"},
        "thungan",
        code=409,
    )


def test_pending_locks_order_and_can_cancel(client):
    f = Flow(client)
    sid = f.full()
    f.pay(sid)
    f.post(
        f"/sessions/{sid}/orders",
        {**f.version(sid), "items": [{"menu_item_id": 1, "qty": 1}]},
        code=409,
    )
    f.post(
        f"/sessions/{sid}/cancel-payment",
        {**f.version(sid), "reason": "Khách gọi thêm"},
    )
    f.order(sid, (1,))


def test_cannot_close_before_cashier(client):
    f = Flow(client)
    sid = f.full()
    f.post(f"/sessions/{sid}/close", {**f.version(sid), "guests_left": True}, code=409)


def test_transfer_preserves_orders_and_link_history(client):
    f = Flow(client)
    f.start()
    sid = f.open()
    f.order(sid)
    f.post(
        f"/sessions/{sid}/transfer",
        {**f.version(sid), "target_table_id": 3, "target_version": 1},
    )
    assert len(f.s(sid)["items"]) == 2
    assert f.s(sid)["tables"][0]["id"] == 3
    assert f.ws()["tables"][0]["status"] == "CLEANING"
    with Session(f.engine) as db:
        assert (
            len(
                list(
                    db.scalars(
                        select(SessionTable).where(SessionTable.session_id == sid)
                    )
                )
            )
            == 2
        )


def test_merge_preserves_origin_and_group_transfer_capacity(client):
    f = Flow(client)
    f.start()
    a = f.open(1)
    f.order(a, (1,))
    b = f.open(2)
    f.order(b, (5,))
    f.post(
        f"/sessions/{a}/merge",
        {**f.version(a), "target_session_id": b, "target_version": f.s(b)["version"]},
    )
    s = f.s(b)
    assert len(s["tables"]) == 2 and len(s["items"]) == 2 and s["guest_count"] == 8
    assert s["orders"][0]["origin_session_id"] == a
    f.post(
        f"/sessions/{b}/transfer",
        {**f.version(b), "target_table_id": 4, "target_version": 1},
        code=422,
    )
    f.post(
        f"/sessions/{b}/transfer",
        {**f.version(b), "target_table_id": 3, "target_version": 1},
    )
    assert len(f.s(b)["items"]) == 2


def test_handover_two_steps_and_permission(client):
    f = Flow(client)
    sid = f.full()
    h = f.post("/handovers", {"recipient_id": 2, "note": "Bàn đang chờ thu ngân"})
    assert f.s(sid)["assigned_to"] == 1 and f.ws()["shift"] is not None
    f.post(f"/handovers/{h['id']}/accept", code=403)
    f.post(f"/handovers/{h['id']}/accept", who="vinh")
    assert f.s(sid, "vinh")["assigned_to"] == 2
    assert f.ws()["shift"] is None


def test_handover_stale_snapshot_rejected(client):
    f = Flow(client)
    sid = f.full()
    h = f.post("/handovers", {"recipient_id": 2, "note": "Tiếp tục phục vụ"})
    f.post(
        f"/sessions/{sid}/tasks",
        {**f.version(sid), "kind": "SUPPORT", "description": "Thêm khăn giấy"},
    )
    f.post(f"/handovers/{h['id']}/accept", who="vinh", code=409)
    assert f.s(sid)["assigned_to"] == 1


def test_report_counts_merged_once(client):
    f = Flow(client)
    f.start()
    a = f.open(1)
    b = f.open(2)
    f.post(
        f"/sessions/{a}/merge",
        {**f.version(a), "target_session_id": b, "target_version": f.s(b)["version"]},
    )
    r = f.get("/reports/shift").json()
    assert r["session_count"] == 1 and r["guest_count"] == 8


def test_seed_idempotent(client):
    from scripts.seed import seed

    f = Flow(client)
    with Session(f.engine) as db, db.begin():
        assert seed(db) is False
    assert len(f.ws()["tables"]) == 18
