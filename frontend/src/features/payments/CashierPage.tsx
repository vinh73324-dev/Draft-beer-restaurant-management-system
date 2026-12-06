import { useState, type ReactNode } from "react";
import { Search, ReceiptText } from "lucide-react";
import { money, time, type Row } from "../../services/api";
import { normalizeSearch } from "../../services/workspace";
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
export function CashierPage({ ws, open, busy, stale, sectionHeader }: Props) {
  const [filter, setFilter] = useState("PENDING"),
    [query, setQuery] = useState("");
  const sessions = ws.sessions.filter((s: Row) => s.payment);
  const pending = sessions.filter((s: Row) => s.payment.status === "PENDING");
  const visible = sessions
    .filter(
      (s: Row) =>
        (!filter || s.payment.status === filter) &&
        normalizeSearch(
          s.tables.map((t: Row) => t.code).join(" ") + " " + s.payment.id,
        ).includes(normalizeSearch(query)),
    )
    .sort(
      (a: Row, b: Row) =>
        Date.parse(a.payment.created_at) - Date.parse(b.payment.created_at),
    );
  return (
    <>
      {sectionHeader(
        "Yêu cầu thanh toán",
        "Ưu tiên yêu cầu gửi trước. Kiểm tra số món và số tiền thực nhận trước khi xác nhận.",
      )}
      <div className="operational-summary">
        <div>
          <span>Đang chờ đối soát</span>
          <strong>{pending.length}</strong>
        </div>
        <div>
          <span>Tổng tiền chờ thu</span>
          <strong className="money-stat">
            {money(
              pending.reduce(
                (n: number, s: Row) => n + Number(s.payment.amount),
                0,
              ),
            )}
          </strong>
        </div>
        <div>
          <span>Đã xác nhận, chưa đóng bàn</span>
          <strong>
            {
              sessions.filter((s: Row) => s.payment.status === "CONFIRMED")
                .length
            }
          </strong>
        </div>
      </div>
      <div className="queue-toolbar">
        <div className="tabs">
          {[
            ["PENDING", "Chờ đối soát"],
            ["CONFIRMED", "Đã xác nhận"],
            ["REJECTED", "Từ chối"],
            ["", "Tất cả"],
          ].map(([id, label]) => (
            <button
              key={id}
              className={filter === id ? "active" : ""}
              aria-pressed={filter === id}
              onClick={() => setFilter(id)}
            >
              {label}
            </button>
          ))}
        </div>
        <div className="search">
          <Search size={18} />
          <input
            aria-label="Tìm yêu cầu thanh toán"
            placeholder="Tìm bàn, mã yêu cầu…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>
      </div>
      <div className="cashier-grid">
        {visible.map((s: Row) => (
          <section className="panel payment-card" key={s.id}>
            <div className="line-between">
              <h2>{s.tables.map((t: Row) => t.code).join(" + ")}</h2>
              <Badge status={s.payment.status} />
            </div>
            <p className="muted">
              Yêu cầu #{s.payment.id} · {time(s.payment.created_at)} ·{" "}
              {s.guest_count} khách
            </p>
            <div className="bill-caption">
              <span>Món / số lượng</span>
              <span>Thành tiền</span>
            </div>
            {s.items
              .filter((i: Row) => i.status !== "CANCELLED")
              .map((i: Row) => (
                <div className="bill-line" key={i.id}>
                  <div>
                    <strong>{i.name}</strong>
                    <small>
                      {i.qty} {i.unit} × {money(i.unit_price)}
                    </small>
                  </div>
                  <strong>{money(i.qty * Number(i.unit_price))}</strong>
                </div>
              ))}
            <div className="bill-total">
              <span>
                {s.payment.status === "CONFIRMED" ? "Đã xác nhận" : "Cần thu"}
              </span>
              <strong>{money(s.payment.amount)}</strong>
            </div>
            {s.payment.status === "CONFIRMED" && (
              <p className="note">
                {s.payment.method === "CASH" ? "Tiền mặt" : "Chuyển khoản"}
                {s.payment.reference ? " · " + s.payment.reference : ""}
              </p>
            )}
            {s.payment.reason && <p className="note">{s.payment.reason}</p>}
            {s.payment.status === "PENDING" && (
              <div className="actions">
                <button
                  className="primary"
                  disabled={busy || stale}
                  onClick={() => open("review", { session: s, approve: true })}
                >
                  Xác nhận đã thu tiền
                </button>
                <button
                  disabled={busy || stale}
                  onClick={() => open("review", { session: s, approve: false })}
                >
                  Từ chối yêu cầu
                </button>
              </div>
            )}
          </section>
        ))}
      </div>
      {!visible.length && (
        <section className="panel empty">
          <ReceiptText size={32} />
          <h2>Không có yêu cầu trong bộ lọc này</h2>
          <p>Yêu cầu mới sẽ xuất hiện khi nhân viên gửi tạm tính.</p>
        </section>
      )}
    </>
  );
}
