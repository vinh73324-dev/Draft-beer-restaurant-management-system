from sqlalchemy import event
from sqlalchemy.orm import Session
from app.domain.models import ActionLog, Assignment
from .test_product import Flow


def select_count(flow, path):
    statements = []

    def record(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            statements.append(statement)

    event.listen(flow.engine, "before_cursor_execute", record)
    try:
        response = flow.get(path)
        assert response.status_code == 200, response.text
        return len(statements), response.json()
    finally:
        event.remove(flow.engine, "before_cursor_execute", record)


def test_read_views_query_count_does_not_grow_per_session(client):
    f = Flow(client)
    f.start()
    f.open(1)
    before, _ = select_count(f, "/reports/shift")
    workspace_before, _ = select_count(f, "/workspace")
    for table_id in range(2, 13):
        f.open(table_id)
    after, report = select_count(f, "/reports/shift")
    assert report["session_count"] == 12
    assert len({row["id"] for row in report["sessions"]}) == 12
    assert after <= before + 1, (before, after)
    workspace_after, payload = select_count(f, "/workspace")
    assert len(payload["sessions"]) == 12
    assert workspace_after <= workspace_before + 1, (
        "workspace",
        workspace_before,
        workspace_after,
    )


def test_workspace_history_has_bounded_queries_and_honors_permissions_before_limit(
    client,
):
    f = Flow(client)
    f.start()
    visible = f.open(1)
    hidden = f.open(7)
    before, _ = select_count(f, "/workspace")
    with Session(f.engine) as db, db.begin():
        db.delete(db.get(Assignment, (1, 2)))
        db.add(
            ActionLog(
                actor_id=2, session_id=visible, action="TEST", detail="Visible marker"
            )
        )
        db.flush()
        db.add_all(
            [
                ActionLog(
                    actor_id=2, session_id=hidden, action="TEST", detail="Hidden marker"
                )
                for _ in range(120)
            ]
        )
    after, workspace = select_count(f, "/workspace")
    assert after <= before + 1, (before, after)
    assert len(workspace["logs"]) <= 100
    assert any(
        log["detail"] == "Visible marker" and log["actor"] == "Vinh"
        for log in workspace["logs"]
    )
    assert not any(log["detail"] == "Hidden marker" for log in workspace["logs"])
