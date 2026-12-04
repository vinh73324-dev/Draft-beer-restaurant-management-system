import type { Dispatch, SetStateAction, ReactNode } from "react";
import { money, time, labels, type Row } from "../../services/api";
import { UtensilsCrossed } from "lucide-react";
import { Badge } from "../../components/Badge";
import { Menu } from "../menu/Menu";
type Props = {
  owned: boolean;
  ws: Row;
  s: Row;
  status: string;
  tables: Row[];
  open: (kind: string, data?: Row) => void;
  busy: boolean;
  stale: boolean;
  itemRow: (item: Row, session: Row) => ReactNode;
  tab: string;
  setTab: Dispatch<SetStateAction<string>>;
  mutate: (path: string, body: Row) => Promise<boolean>;
  setSelected: Dispatch<SetStateAction<number>>;
};

export function TableDetailPage({
  owned,
  ws,
  s,
  status,
  tables,
  open,
  busy,
  stale,
  itemRow,
  tab,
  setTab,
  mutate,
  setSelected,
}: Props) {
  return (
    <>
      <button className="back" onClick={() => setSelected(0)}>
        ← Về sơ đồ bàn
      </button>
      <div className="session-heading">
        <div>
          <span className="eyebrow">PHIÊN PHỤC VỤ #{s.id}</span>
          <h1 tabIndex={-1}>{s.tables.map((t: Row) => t.code).join(" + ")}</h1>
          <p>
            {s.guest_count} khách · Phụ trách{" "}
            {ws.team.find((x: Row) => x.id === s.assigned_to)?.name} · Mở lúc{" "}
            {time(s.opened_at)}
          </p>
        </div>
        <strong className="session-total">
          {money(s.total)}
          <small>Tạm tính các lượt gọi</small>
        </strong>
      </div>
      {s.note && <p className="note">{s.note}</p>}
      {!owned && (
        <p className="warning">
          Bạn đang xem phiên do nhân viên khác phụ trách. Các thao tác thay đổi
          được khóa.
        </p>
      )}
      <div className="tabs session-tabs">
        {[
          ["details", "Các lượt gọi"],
          ["menu", "Gọi thêm món"],
          ["tasks", "Chăm sóc & sự cố"],
          ["payment", "Tạm tính"],
        ].map(([id, label]) => (
          <button
            key={id}
            className={tab === id ? "active" : ""}
            onClick={() => setTab(id)}
          >
            {label}
          </button>
        ))}
      </div>
      {tab === "menu" && (
        <Menu
          ws={ws}
          s={s}
          busy={busy || stale}
          onSave={async (lines) => {
            const ok = await mutate("/sessions/" + s.id + "/orders", {
              expected_version: s.version,
              items: lines.map((l) => ({
                menu_item_id: l.id,
                qty: l.qty,
                note: l.note,
              })),
            });
            if (ok) setTab("details");
            return ok;
          }}
        />
      )}
      {tab === "details" && (
        <div className="detail-grid">
          <section className="panel">
            <div className="section-head">
              <div>
                <h2>Lịch sử gọi món</h2>
                <p>Mỗi lượt gọi được lưu riêng, giữ nguyên đơn giá.</p>
              </div>
              <button
                className="primary"
                disabled={
                  !owned ||
                  busy ||
                  stale ||
                  ["PENDING", "CONFIRMED"].includes(s.payment?.status)
                }
                onClick={() => setTab("menu")}
              >
                + Gọi món
              </button>
            </div>
            {s.orders.map((o: Row) => (
              <div className="order-group" key={o.id}>
                <div className="line-between">
                  <h3>
                    Lượt #{o.id} <small>{time(o.created_at)}</small>
                  </h3>
                  {!o.sent_at &&
                    s.items.some(
                      (i: Row) => i.order_id === o.id && i.status === "DRAFT",
                    ) && (
                      <button
                        disabled={!owned || busy || stale}
                        className="primary"
                        onClick={() => open("send", { order: o, session: s })}
                      >
                        Gửi đến bếp/quầy
                      </button>
                    )}
                </div>
                {s.items
                  .filter((i: Row) => i.order_id === o.id)
                  .map((i: Row) => itemRow(i, s))}
              </div>
            ))}
            {!s.items.length && (
              <div className="empty">
                <UtensilsCrossed size={32} />
                <h3>Chưa có lượt gọi món</h3>
                <p>Mở thực đơn để tiếp nhận yêu cầu của khách.</p>
              </div>
            )}
          </section>
          <aside className="panel session-actions">
            <h2>Thao tác phiên</h2>
            <p className="muted">
              Thay đổi vị trí vẫn giữ toàn bộ phiếu gọi món.
            </p>
            <button
              disabled={
                !owned ||
                stale ||
                busy ||
                (!!s.payment &&
                  ["PENDING", "CONFIRMED"].includes(s.payment.status))
              }
              onClick={() => open("transfer", { session: s })}
            >
              Chuyển sang bàn trống
            </button>
            <button
              disabled={
                !owned ||
                stale ||
                busy ||
                (!!s.payment &&
                  ["PENDING", "CONFIRMED"].includes(s.payment.status))
              }
              onClick={() => open("merge", { session: s })}
            >
              Gộp với phiên khác
            </button>
            <hr />
            <h3>Việc cần tiếp tục</h3>
            <p>
              {
                s.items.filter(
                  (i: Row) => !["SERVED", "CANCELLED"].includes(i.status),
                ).length
              }{" "}
              dòng món chưa hoàn tất
            </p>
            <p>
              {s.tasks.filter((t: Row) => t.status === "OPEN").length} yêu
              cầu/sự cố cần xử lý
            </p>
            <button onClick={() => setTab("payment")}>Xem tạm tính →</button>
          </aside>
        </div>
      )}
      {tab === "tasks" && (
        <section className="panel">
          <div className="section-head">
            <div>
              <h2>Chăm sóc & sự cố</h2>
              <p>Ghi rõ việc cần làm, đóng khi đã xử lý thực tế.</p>
            </div>
            <button
              className="primary"
              disabled={!owned || busy || stale}
              onClick={() => open("task", { session: s })}
            >
              + Ghi nhận yêu cầu
            </button>
          </div>
          {s.tasks.map((t: Row) => (
            <div className="task-row" key={t.id}>
              <div>
                <Badge status={t.status} />
                <h3>
                  {labels[t.kind]} · #{t.id}
                </h3>
                <p>{t.description}</p>
                <small>
                  {time(t.created_at)}
                  {t.item_id ? " · Món #" + t.item_id : ""} · {t.affected_qty}{" "}
                  phần ảnh hưởng
                </small>
                {t.resolution && (
                  <p className="note">Kết quả: {t.resolution}</p>
                )}
              </div>
              {t.status === "OPEN" && (
                <button
                  disabled={!owned || stale || busy}
                  onClick={() => open("resolve", { task: t, session: s })}
                >
                  Ghi kết quả xử lý
                </button>
              )}
            </div>
          ))}
          {!s.tasks.length && (
            <p className="empty">Chưa có yêu cầu hoặc sự cố được ghi nhận.</p>
          )}
        </section>
      )}
      {tab === "payment" && (
        <section className="panel bill">
          <div className="section-head">
            <div>
              <h2>Tạm tính phiên #{s.id}</h2>
              <p>Kiểm tra từng lượt gọi trước khi gửi thu ngân.</p>
            </div>
            <button onClick={() => window.print()}>In tạm tính</button>
          </div>
          <div className="receipt-only">
            <h2>HIÊN BIA · TẠM TÍNH</h2>
            <p>
              {s.tables.map((t: Row) => t.code).join(" + ")} · Phiên #{s.id}
            </p>
          </div>
          {s.items.map((i: Row) => (
            <div
              className={
                "bill-line " + (i.status === "CANCELLED" ? "cancelled" : "")
              }
              key={i.id}
            >
              <span>
                {i.name}
                <small>
                  {i.qty} {i.unit} × {money(i.unit_price)} · {labels[i.status]}
                </small>
              </span>
              <strong>
                {money(
                  i.status === "CANCELLED" ? 0 : Number(i.unit_price) * i.qty,
                )}
              </strong>
            </div>
          ))}
          <div className="bill-total">
            <span>Tổng tạm tính</span>
            <strong>{money(s.total)}</strong>
          </div>
          {s.payment && (
            <div className="payment-status">
              <Badge status={s.payment.status} />
              <p>
                Yêu cầu #{s.payment.id} · {money(s.payment.amount)}
              </p>
              {s.payment.reason && <p>{s.payment.reason}</p>}
            </div>
          )}
          <p className="muted">
            Tạm tính chưa phải xác nhận đã thu tiền. Chỉ thu ngân xác nhận sau
            khi đối chiếu.
          </p>
          <div className="actions no-print">
            {!["PENDING", "CONFIRMED"].includes(s.payment?.status) && (
              <button
                className="primary"
                disabled={!owned || stale || busy}
                onClick={() => open("payment", { session: s })}
              >
                Gửi yêu cầu thu ngân
              </button>
            )}
            {s.payment?.status === "PENDING" && (
              <button
                disabled={!owned || stale || busy}
                onClick={() => open("cancel-payment", { session: s })}
              >
                Hủy yêu cầu để điều chỉnh
              </button>
            )}
            {s.payment?.status === "CONFIRMED" && (
              <button
                className="primary"
                disabled={!owned || stale || busy}
                onClick={() => open("close", { session: s })}
              >
                Kết thúc phục vụ
              </button>
            )}
          </div>
          <small className="receipt-only">
            Chứng từ minh họa đồ án · Không phải hóa đơn điện tử.
          </small>
        </section>
      )}
    </>
  );
}
