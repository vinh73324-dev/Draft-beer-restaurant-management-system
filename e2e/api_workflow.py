"""Real HTTP acceptance on a disposable demo DB. Uses free B13/B14/B15.
Run only against the local full product, with DEMO_PASSWORD set.
"""

import os, sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import httpx
from tests.test_product import Flow
from functools import partial
from decimal import Decimal


def run():
    password = os.environ["DEMO_PASSWORD"]
    url = os.getenv("E2E_BASE_URL", "http://127.0.0.1:8000")
    c = httpx.Client(base_url=url, timeout=20)
    f = Flow((c, None))
    f.login = partial(f.login, password=password)
    steps = []

    def done(s):
        steps.append(s)
        print(s, flush=True)

    if not f.ws()["shift"]:
        f.start()
    a = f.open(13)
    oid = f.order(a)
    f.send(a, oid)
    f.ready(a)
    f.served(a)
    done("Mở bàn, tạo món ăn + bia, phân tuyến và phục vụ")
    b = f.open(14)
    oid = f.order(b, (6,))
    f.send(b, oid)
    i = f.s(b)["items"][0]
    f.post(
        f"/items/{i['id']}/prepare",
        {**f.version(b), "status": "UNAVAILABLE", "reason": "Hết món trong ca"},
        "bep",
    )
    f.post(
        f"/items/{i['id']}/change",
        {**f.version(b), "qty": 0, "reason": "Khách đồng ý hủy và đổi nước"},
    )
    task = f.s(b)["tasks"][0]
    f.post(
        f"/tasks/{task['id']}/resolve",
        {**f.version(b), "resolution": "Đã báo khách và hủy món"},
    )
    oid = f.order(b, (3,))
    f.send(b, oid)
    f.ready(b)
    f.served(b)
    done("Món hết -> hủy có dấu vết -> gọi thêm lượt mới")
    t = next(t for t in f.ws()["tables"] if t["id"] == 15)
    f.post(
        f"/sessions/{a}/transfer",
        {**f.version(a), "target_table_id": 15, "target_version": t["version"]},
    )
    f.post(
        f"/sessions/{a}/merge",
        {**f.version(a), "target_session_id": b, "target_version": f.s(b)["version"]},
    )
    assert Decimal(f.s(b)["total"]) == 104000
    done("Chuyển và gộp giữ order, đúng tạm tính 104000 VND")
    f.post(
        f"/sessions/{b}/tasks",
        {**f.version(b), "kind": "SUPPORT", "description": "Bổ sung cốc và đá"},
    )
    task = f.s(b)["tasks"][-1]
    f.post(
        f"/tasks/{task['id']}/resolve",
        {**f.version(b), "resolution": "Đã bổ sung đầy đủ"},
    )
    h = f.post(
        "/handovers",
        {"recipient_id": 2, "note": "Bàn đã ăn xong; tiếp tục yêu cầu thanh toán"},
    )
    assert f.s(b)["assigned_to"] == 1
    f.post(f"/handovers/{h['id']}/accept", who="vinh")
    assert f.s(b, "vinh")["assigned_to"] == 2
    done("Bàn giao hai bước, giữ việc và dữ liệu")
    f.post(f"/sessions/{b}/payment-request", f.version(b, "vinh"), "vinh")
    p = f.s(b, "vinh")["payment"]
    f.post(
        f"/payments/{p['id']}/review",
        {
            **f.version(b, "vinh"),
            "approve": True,
            "amount": p["amount"],
            "method": "CASH",
        },
        "vinh",
        code=403,
    )
    f.post(
        f"/payments/{p['id']}/review",
        {
            **f.version(b, "vinh"),
            "approve": False,
            "reason": "Cần đối chiếu khoản tiền khách đưa",
        },
        "thungan",
    )
    f.post(f"/sessions/{b}/payment-request", f.version(b, "vinh"), "vinh")
    p = f.s(b, "vinh")["payment"]
    f.post(
        f"/payments/{p['id']}/review",
        {
            **f.version(b, "vinh"),
            "approve": True,
            "amount": p["amount"],
            "method": "CASH",
        },
        "thungan",
    )
    done("Chặn WAITER xác nhận, từ chối/gửi lại/xác nhận CASHIER")
    f.post(
        f"/sessions/{b}/close", {**f.version(b, "vinh"), "guests_left": True}, "vinh"
    )
    for tid in [13, 14, 15]:
        t = next(t for t in f.ws("vinh")["tables"] if t["id"] == tid)
        assert t["status"] == "CLEANING"
        f.post(f"/tables/{tid}/clean", {"expected_version": t["version"]}, "vinh")
    assert all(
        t["status"] == "EMPTY"
        for t in f.ws("vinh")["tables"]
        if t["id"] in [13, 14, 15]
    )
    done("Đóng phiên -> CLEANING -> dọn -> EMPTY")
    report = f.get("/reports/shift", who="vinh").json()
    assert report["session_count"] >= 1
    result = {
        "status": "PASS",
        "transport": "HTTP",
        "database_expected": "MySQL (verify /health)",
        "steps": steps,
        "amount": "104000",
        "session_id": b,
        "health": c.get("/health").json(),
        "report": report,
    }
    out = Path(__file__).resolve().parents[1] / ".local/e2e-http-result.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    c.close()


if __name__ == "__main__":
    run()
