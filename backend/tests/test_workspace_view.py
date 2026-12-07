from sqlalchemy.orm import Session
from app.application.services.common import session_view
from app.domain.models import TableSession
from .test_product import Flow


def test_batch_workspace_preserves_snapshot_prices_cancelled_items_and_latest_payment(
    client,
):
    f = Flow(client)
    sid = f.full()
    f.order(sid, (6,))
    item = f.s(sid)["items"][-1]
    f.post(
        f"/items/{item['id']}/change",
        {**f.version(sid), "qty": 0, "reason": "Khách hủy món nháp"},
    )
    f.pay(sid)
    f.post(
        f"/sessions/{sid}/cancel-payment",
        {**f.version(sid), "reason": "Kiểm tra lại phiếu"},
    )
    f.pay(sid)
    empty = f.open(2)
    actual = {s["id"]: s for s in f.ws()["sessions"]}
    with Session(f.engine) as db:
        for session_id in [sid, empty]:
            assert actual[session_id] == session_view(
                db, db.get(TableSession, session_id)
            )
    assert actual[sid]["payment"]["status"] == "PENDING"
    assert actual[sid]["total"] == "80000"
