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
  const incoming = ws.handovers.filter(
    (h: Row) => h.to_user === u.id && h.status === "PENDING",
  );
  const outgoing = ws.handovers.filter(
    (h: Row) => h.from_user === u.id && h.status === "PENDING",
  );
  return (
    <>
      {sectionHeader(
        "Bàn giao ca",
        "Người nhận kiểm tra công việc và xác nhận trước khi chuyển trách nhiệm.",
      )}
      <div className="operational-summary">
        <div>
          <span>Phiên đang phụ trách</span>
          <strong>{mySessions.length}</strong>
        </div>
        <div>
          <span>Bàn giao cần tiếp nhận</span>
          <strong>{incoming.length}</strong>
        </div>
        <div>
          <span>Đang chờ người nhận</span>
          <strong>{outgoing.length}</strong>
        </div>
      </div>
      <section className="panel">
        <div className="section-head">
          <div>
            <h2>{mySessions.length} phiên bạn đang phụ trách</h2>
            <p>{ws.shift ? "Ca đang hoạt động." : "Bạn chưa nhận ca."}</p>
          </div>
          <button
            className="primary"
            disabled={!ws.shift || busy || stale || outgoing.length > 0}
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
        {!mySessions.length && (
          <p className="note">
            Bạn chưa có phiên phục vụ đang mở. Có thể bàn giao để kết thúc ca
            sau khi kiểm tra công việc.
          </p>
        )}
        {outgoing.length > 0 && (
          <p className="note">
            Đã có bàn giao chờ xác nhận. Nếu công việc thay đổi, hãy hủy phiếu
            cũ và tạo lại trước khi người nhận tiếp nhận.
          </p>
        )}
      </section>
      <h2 className="space-top">Phiếu bàn giao</h2>
      {ws.handovers
        .slice()
        .sort(
          (a: Row, b: Row) =>
            Number(b.status === "PENDING") - Number(a.status === "PENDING") ||
            b.id - a.id,
        )
        .map((h: Row) => (
          <section className="panel handover-card" key={h.id}>
            <div className="line-between">
              <h3>
                #{h.id} · {ws.team.find((x: Row) => x.id === h.from_user)?.name}{" "}
                → {ws.team.find((x: Row) => x.id === h.to_user)?.name}
              </h3>
              <Badge status={h.status} />
            </div>
            <p className="handover-direction">
              {h.to_user === u.id
                ? "Bạn là người tiếp nhận"
                : "Bạn là người bàn giao"}
            </p>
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
      {!ws.handovers.length && (
        <p className="empty panel">
          Chưa có phiếu bàn giao. Phiếu gửi và nhận của bạn sẽ hiển thị tại đây.
        </p>
      )}
    </>
  );
}
