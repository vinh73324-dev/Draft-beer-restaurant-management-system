import type { ReactNode } from "react";
import { money, type Row } from "../../services/api";

import { Badge } from "../../components/Badge";

type Props = {
  ws: Row;
  status: string;
  tables: Row[];
  open: (kind: string, data?: Row) => void;
  busy: boolean;
  stale: boolean;
  sectionHeader: (title: string, description: string) => ReactNode;
};

export function CashierPage({
  ws,
  status,
  tables,
  open,
  busy,
  stale,
  sectionHeader,
}: Props) {
  return (
    <>
      {sectionHeader(
        "Yêu cầu thanh toán",
        "Đối chiếu tạm tính và thực tế thu tiền trước khi xác nhận.",
      )}
      <div className="cashier-grid">
        {ws.sessions
          .filter((x: Row) => x.payment)
          .sort(
            (a: Row, b: Row) =>
              (a.payment.status === "PENDING" ? -1 : 1) -
              (b.payment.status === "PENDING" ? -1 : 1),
          )
          .map((x: Row) => (
            <section className="panel" key={x.id}>
              <div className="line-between">
                <h2>{x.tables.map((t: Row) => t.code).join(" + ")}</h2>
                <Badge status={x.payment.status} />
              </div>
              <p className="muted">
                Yêu cầu #{x.payment.id} · Phiên #{x.id}
              </p>
              {x.items
                .filter((i: Row) => i.status !== "CANCELLED")
                .map((i: Row) => (
                  <div className="bill-line" key={i.id}>
                    <span>
                      {i.qty} × {i.name}
                    </span>
                    <strong>{money(i.qty * Number(i.unit_price))}</strong>
                  </div>
                ))}
              <div className="bill-total">
                <span>Cần thu</span>
                <strong>{money(x.payment.amount)}</strong>
              </div>
              {x.payment.reason && <p className="note">{x.payment.reason}</p>}
              {x.payment.status === "PENDING" && (
                <div className="actions">
                  <button
                    className="primary"
                    disabled={busy || stale}
                    onClick={() =>
                      open("review", { session: x, approve: true })
                    }
                  >
                    Xác nhận đã thu tiền
                  </button>
                  <button
                    disabled={busy || stale}
                    onClick={() =>
                      open("review", { session: x, approve: false })
                    }
                  >
                    Từ chối yêu cầu
                  </button>
                </div>
              )}
            </section>
          ))}
      </div>
      {!ws.sessions.some((x: Row) => x.payment) && (
        <p className="empty panel">Chưa có yêu cầu thanh toán.</p>
      )}
    </>
  );
}
