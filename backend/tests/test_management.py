from .test_product import Flow


def menu_payload(row, **changes):
    data = {
        k: row[k]
        for k in ("name", "unit", "price", "station", "available", "category_id")
    }
    return dict(data, expected_revision=row["revision"], **changes)


def test_manager_permissions_and_price_snapshot(client):
    f = Flow(client)
    f.start()
    sid = f.open()
    oid = f.order(sid)
    old = f.s(sid)["items"][0]
    for actor in ("tuyen", "thungan", "bep", "quay"):
        assert f.get("/management", actor).status_code == 403
        f.post(
            "/management/tables/1",
            {"expected_version": 1, "code": "B01", "area_id": 1, "capacity": 6},
            actor,
            code=403,
        )
    catalog = f.get("/management", "quanly").json()
    assert all("password_hash" not in row for row in catalog["staff"])
    row = next(m for m in catalog["menu"] if m["id"] == old["menu_item_id"])
    body = menu_payload(row)
    body["price"] = "35000"
    f.post(f"/management/menu/{row['id']}", body, "quanly", key="new-price")
    # Lost-response retries cannot apply twice or reject their own revision.
    f.post(f"/management/menu/{row['id']}", body, "quanly", key="new-price")
    f.post(f"/management/menu/{row['id']}", body, "quanly", code=409)
    assert f.s(sid)["items"][0]["unit_price"] == old["unit_price"]
    assert f.get("/reports/shift", "quanly").status_code == 200
    # The manager is not a cashier, even when sending requests directly.
    assert f.get("/workspace", "quanly").json()["user"]["role_code"] == "MANAGER"
    f.post(
        "/tables/1/open", {"expected_version": 1, "guest_count": 2}, "quanly", code=403
    )
    f.send(sid, oid)
    f.ready(sid)
    f.served(sid)
    f.pay(sid)
    session = f.s(sid)
    f.post(
        f"/payments/{session['payment']['id']}/review",
        {
            **f.version(sid),
            "approve": True,
            "amount": session["total"],
            "method": "CASH",
        },
        "quanly",
        code=403,
    )


def test_manager_blocks_occupied_tables_and_active_staff(client):
    f = Flow(client)
    f.start()
    f.open()
    data = f.get("/management", "quanly").json()
    table = data["tables"][0]
    f.post(
        "/management/tables/1",
        {
            "expected_version": table["version"],
            "code": "X01",
            "area_id": 2,
            "capacity": 8,
        },
        "quanly",
        code=409,
    )
    row = next(u for u in data["staff"] if u["username"] == "tuyen")
    body = {
        "expected_revision": row["revision"],
        "name": row["name"],
        "role_code": "CASHIER",
        "is_active": True,
        "area_ids": [],
    }
    f.post(f"/management/staff/{row['id']}", body, "quanly", code=409)


def test_manager_staff_permissions_revoke_old_tokens_and_prevent_self_lock(client):
    f = Flow(client)
    f.login("vinh")
    data = f.get("/management", "quanly").json()
    row = next(u for u in data["staff"] if u["username"] == "vinh")
    body = {
        "expected_revision": row["revision"],
        "name": row["name"],
        "role_code": "BAR",
        "is_active": True,
        "area_ids": [],
    }
    f.post(f"/management/staff/{row['id']}", body, "quanly")
    assert f.get("/workspace", "vinh").status_code == 401
    f.login("vinh")
    assert f.ws("vinh")["user"]["station_name"] == "Quầy đồ uống"
    row = next(u for u in data["staff"] if u["username"] == "quanly")
    body.update(
        expected_revision=row["revision"],
        name=row["name"],
        role_code="MANAGER",
        is_active=False,
    )
    f.post(f"/management/staff/{row['id']}", body, "quanly", code=409)


def test_station_payload_hides_finance_other_stations_and_unsent_drafts(client):
    f = Flow(client)
    f.start()
    sid = f.open()
    oid = f.order(sid)
    assert f.ws("bep")["sessions"] == []  # drafts are not preparation tickets
    f.send(sid, oid)
    for actor, station in (("bep", "KITCHEN"), ("quay", "BAR")):
        ws = f.ws(actor)
        assert ws["user"]["role_name"] == "Nhân viên chế biến"
        assert ws["menu"] == [] and ws["team"] == []
        session = ws["sessions"][0]
        assert "payment" not in session and "total" not in session
        assert all(
            i["station"] == station and "unit_price" not in i for i in session["items"]
        )
        item = session["items"][0]
        result = f.post(
            f"/items/{item['id']}/prepare",
            {"expected_version": session["version"], "status": "PREPARING"},
            actor,
        )
        assert "total" not in result and "payment" not in result
        assert all(
            i["station"] == station and "unit_price" not in i for i in result["items"]
        )
        assert all(log["actor"] == ws["user"]["name"] for log in f.ws(actor)["logs"])
        assert f.get("/reports/shift", actor).status_code == 403


def test_manager_resolves_incident_without_changing_bill(client):
    f = Flow(client)
    f.start()
    sid = f.open()
    f.order(sid)
    f.post(
        f"/sessions/{sid}/tasks",
        {**f.version(sid), "kind": "SUPPORT", "description": "Khách cần thêm ghế"},
    )
    before = f.s(sid)
    task = before["tasks"][0]
    body = {**f.version(sid), "resolution": "Đã mang ghế và xác nhận với khách"}
    f.post(f"/tasks/{task['id']}/resolve", body, "bep", code=403)
    f.post(f"/tasks/{task['id']}/resolve", body, "quanly")
    after = f.s(sid)
    assert after["total"] == before["total"]
    assert after["tasks"][0]["status"] == "RESOLVED"
    assert after["tasks"][0]["resolved_by"] == 7


def test_pending_handover_blocks_changing_recipient_access(client):
    f = Flow(client)
    f.start()
    f.open()
    f.post("/handovers", {"recipient_id": 2, "note": "Bàn giao cho ca sau"})
    data = f.get("/management", "quanly").json()
    row = next(u for u in data["staff"] if u["username"] == "vinh")
    body = {
        "expected_revision": row["revision"],
        "name": row["name"],
        "role_code": "BAR",
        "is_active": True,
        "area_ids": [],
    }
    f.post(f"/management/staff/{row['id']}", body, "quanly", code=409)
