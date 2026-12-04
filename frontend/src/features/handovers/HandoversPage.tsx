import type { ReactNode } from "react";
import { time, labels, type Row } from "../../services/api";

import { Badge } from "../../components/Badge";

type Props = {
  ws: Row;
  u: Row;
  status: string;
  tables: Row[];
  open: (kind: string, data?: Row) => void;
  busy: boolean;
  stale: boolean;
  sectionHeader: (title: string, description: string) => ReactNode;
  mySessions: Row[];
};

export function HandoversPage({
  ws,
  u,
  status,
  tables,
  open,
  busy,
  stale,
  sectionHeader,
  mySessions,
}: Props) {
  return (
    <>
      {sectionHeader(
        "Bàn giao ca",
        "Người nhận kiểm tra công việc và xác nhận trước khi chuyển trách nhiệm.",
      )}
      <section className="panel">
        <div className="section-head">
          <div>
            <h2>{mySessions.length} phiên bạn đang phụ trách</h2>
            <p>{ws.shift ? "Ca đang hoạt động." : "Bạn chưa nhận ca."}</p>
          </div>
          <button
            className="primary"
            disabled={!ws.shift || busy || stale}
            onClick={() => open("handover")}
          >
            Tạo bàn giao
          </button>
        </div>
        {mySessions.map((x: Row) => (
          <div className="handover-session" key={x.id}>
            <strong>
              {x.tables.map((t: Row) => t.code).join(" + ")} · {x.guest_count}{" "}
              khách
            </strong>
            <p>
              {
                x.items.filter(
                  (i: Row) => !["SERVED", "CANCELLED"].includes(i.status),
                ).length
              }{" "}
              dòng món chưa xong ·{" "}
              {x.tasks.filter((t: Row) => t.status === "OPEN").length} yêu cầu
              còn chờ ·{" "}
              {x.payment ? labels[x.payment.status] : "Chưa yêu cầu thanh toán"}
            </p>
            {x.note && <small>{x.note}</small>}
          </div>
        ))}
      </section>
      <h2 className="space-top">Phiếu bàn giao</h2>
      {ws.handovers
        .slice()
        .reverse()
        .map((h: Row) => (
          <section className="panel handover-card" key={h.id}>
            <div className="line-between">
              <h3>
                #{h.id} · {ws.team.find((x: Row) => x.id === h.from_user)?.name}{" "}
                → {ws.team.find((x: Row) => x.id === h.to_user)?.name}
              </h3>
              <Badge status={h.status} />
            </div>
            <p>{h.note}</p>
            <small>{time(h.created_at)}</small>
            {JSON.parse(h.snapshot).map((x: Row) => (
              <div className="handover-session" key={x.id}>
                <strong>
                  {x.view.tables.map((t: Row) => t.code).join(" + ")} · Phiên #
                  {x.id}
                </strong>
                <p>
                  {x.view.items
                    .filter(
                      (i: Row) => !["SERVED", "CANCELLED"].includes(i.status),
                    )
                    .map(
                      (i: Row) =>
                        i.qty + " " + i.name + " (" + labels[i.status] + ")",
                    )
                    .join(", ") || "Món đã hoàn tất"}
                </p>
                {x.view.tasks
                  .filter((t: Row) => t.status === "OPEN")
                  .map((t: Row) => (
                    <p key={t.id}>
                      {labels[t.kind]}: {t.description}
                    </p>
                  ))}
                <p>
                  {x.view.payment
                    ? labels[x.view.payment.status]
                    : "Chưa yêu cầu thanh toán"}
                </p>
              </div>
            ))}
            {h.status === "PENDING" && (
              <div className="actions">
                {h.to_user === u.id ? (
                  <button
                    className="primary"
                    disabled={busy || stale}
                    onClick={() => open("accept", { handover: h })}
                  >
                    Xác nhận tiếp nhận toàn bộ
                  </button>
                ) : (
                  <button
                    disabled={busy || stale}
                    onClick={() => open("cancel-handover", { handover: h })}
                  >
                    Hủy bản bàn giao
                  </button>
                )}
              </div>
            )}
          </section>
        ))}
    </>
  );
}
