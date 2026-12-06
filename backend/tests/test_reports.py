from datetime import datetime
from sqlalchemy.orm import Session
from app.domain.models import TableSession
from .test_product import Flow


def test_report_uses_vietnam_day_and_preserves_area_permissions(client, monkeypatch):
    f = Flow(client)
    f.start()
    sid = f.open()
    with Session(f.engine) as db, db.begin():
        db.get(TableSession, sid).opened_at = datetime(2026, 12, 4, 18, 30)
    r = f.get(
        "/reports/shift?start=2026-12-05T00:00:00%2B07:00&end=2026-12-05T02:00:00%2B07:00"
    )
    assert r.status_code == 200
    data = r.json()
    assert data["session_count"] == 1
    assert data["start"] == "2026-12-04T17:00:00Z"
    assert data["sessions"][0]["tables"] == ["B01"]
    assert data["sessions"][0]["total"] == "0"
    assert data["sessions"][0]["opened_at"].endswith("Z")
    from app.presentation.api.v1.endpoints import reports

    monkeypatch.setattr(reports, "now", lambda: datetime(2026, 12, 5, 1))
    default_report = f.get("/reports/shift").json()
    assert default_report["session_count"] == 1
    assert default_report["start"] == "2026-12-04T17:00:00Z"
    assert f.get("/reports/shift?area_id=999").status_code == 403
    assert f.get("/reports/shift", who="bep").status_code == 403


def test_report_rejects_invalid_and_reversed_ranges(client):
    f = Flow(client)
    assert f.get("/reports/shift?start=not-a-date").status_code == 422
    assert f.get("/reports/shift?start=2026-12-05&end=2026-12-04").status_code == 422


def test_closed_session_retains_table_and_confirmed_amount_in_report(client):
    f = Flow(client)
    sid = f.full()
    f.pay(sid)
    payment = f.s(sid)["payment"]
    f.post(
        f"/payments/{payment['id']}/review",
        {**f.version(sid), "approve": True, "amount": payment["amount"], "method": "CASH"},
        "thungan",
    )
    f.post(f"/sessions/{sid}/close", {**f.version(sid), "guests_left": True})
    report = f.get("/reports/shift").json()
    row = next(row for row in report["sessions"] if row["id"] == sid)
    assert row["tables"] == ["B01"]
    assert row["confirmed_amount"] == payment["amount"]
    assert row["status"] == "CLOSED"
