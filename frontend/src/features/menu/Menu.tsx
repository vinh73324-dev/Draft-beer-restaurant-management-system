import { useState } from "react";
import { money, Row } from "../../services/api";
import { useCart } from "./cart";
import { normalizeSearch } from "../../services/workspace";
import { Beer, UtensilsCrossed } from "lucide-react";
export function Menu({
  ws,
  s,
  onSave,
  busy,
}: {
  ws: Row;
  s: Row;
  onSave: (items: Row[]) => Promise<boolean>;
  busy: boolean;
}) {
  const [query, setQuery] = useState(""),
    [cat, setCat] = useState(0),
    [show, setShow] = useState(false),
    [availableOnly, setAvailableOnly] = useState(false);
  const store = useCart(),
    key = ws.user.id + ":" + s.id,
    lines = store.drafts[key] || [];
  const menu = ws.menu.filter(
    (m: Row) =>
      (!cat || m.category_id === cat) &&
      (!availableOnly || m.available) &&
      normalizeSearch(m.name).includes(normalizeSearch(query)),
  );
  const locked =
    ["PENDING", "CONFIRMED"].includes(s.payment?.status) ||
    s.assigned_to !== ws.user.id;
  return (
    <div className={"order-layout " + (show ? "show-cart" : "")}>
      <section>
        <div className="section-head">
          <div>
            <h2>Chọn món</h2>
            <p>
              Phiên #{s.id} · {s.tables.map((t: Row) => t.code).join(" + ")}
            </p>
          </div>
          <button className="mobile-only" onClick={() => setShow(true)}>
            Xem phiếu ({lines.length})
          </button>
        </div>
        <input
          aria-label="Tìm món"
          placeholder="Tìm món ăn, đồ uống…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <div className="tabs categories">
          <button className={!cat ? "active" : ""} onClick={() => setCat(0)}>
            Tất cả
          </button>
          {ws.categories.map((c: Row) => (
            <button
              key={c.id}
              className={cat === c.id ? "active" : ""}
              onClick={() => setCat(c.id)}
            >
              {c.name}
            </button>
          ))}
        </div>
        <div className="menu-toolbar">
          <span>{menu.length} món phù hợp</span>
          <button
            aria-pressed={availableOnly}
            className={availableOnly ? "selected-filter" : ""}
            onClick={() => setAvailableOnly(!availableOnly)}
          >
            Chỉ món còn phục vụ
          </button>
        </div>
        <div className="menu-grid">
          {menu.map((m: Row) => (
            <button
              className="menu-item"
              key={m.id}
              disabled={!m.available || locked || busy}
              onClick={() => store.add(key, m)}
            >
              <span
                className={
                  "menu-mark " +
                  (m.station === "BAR" ? "drink-mark" : "food-mark")
                }
              >
                {m.station === "BAR" ? (
                  <Beer size={18} />
                ) : (
                  <UtensilsCrossed size={18} />
                )}
                {m.station === "BAR" ? "ĐỒ UỐNG" : "MÓN ĂN"}
              </span>
              <strong>{m.name}</strong>
              <small>
                {m.unit} · {m.available ? "Còn phục vụ" : "Tạm hết"}
              </small>
              <span className="menu-bottom">
                <b>{money(m.price)}</b>
                <span aria-hidden>＋</span>
              </span>
            </button>
          ))}
        </div>
        {!menu.length && <p className="empty">Không có món khớp tìm kiếm.</p>}
      </section>
      <aside className="cart panel">
        <button className="mobile-only" onClick={() => setShow(false)}>
          Về thực đơn
        </button>
        <h2>Phiếu gọi món</h2>
        <p className="muted">Xác nhận lại với khách trước khi lưu.</p>
        {locked && (
          <p className="warning">
            Phiên đang khóa thanh toán hoặc thuộc người khác.
          </p>
        )}
        {!lines.length && (
          <p className="empty">Chọn món ở thực đơn để thêm vào phiếu.</p>
        )}
        <fieldset disabled={busy || locked}>
          {lines.map((l: Row) => (
            <div className="cart-line" key={l.id}>
              <strong>{l.name}</strong>
              <div className="line-between">
                <small>
                  {money(l.price)} / {l.unit}
                </small>
                <div className="stepper">
                  <button
                    type="button"
                    aria-label={"Giảm " + l.name}
                    onClick={() => store.update(key, l.id, { qty: l.qty - 1 })}
                  >
                    −
                  </button>
                  <span>{l.qty}</span>
                  <button
                    type="button"
                    aria-label={"Tăng " + l.name}
                    disabled={l.qty >= 100}
                    onClick={() => store.update(key, l.id, { qty: l.qty + 1 })}
                  >
                    +
                  </button>
                </div>
              </div>
              <input
                aria-label={"Ghi chú " + l.name}
                placeholder="Ít cay, không hành…"
                maxLength={500}
                value={l.note}
                onChange={(e) =>
                  store.update(key, l.id, { note: e.target.value })
                }
              />
            </div>
          ))}
          <div className="cart-total">
            <span>Tạm tính phiếu nháp</span>
            <strong>
              {money(
                lines.reduce(
                  (n: number, l: Row) => n + Number(l.price) * l.qty,
                  0,
                ),
              )}
            </strong>
          </div>
          <small className="muted">
            Phiếu được lưu nháp để kiểm tra trước khi gửi bếp/quầy.
          </small>
          <button
            className="primary full"
            disabled={!lines.length}
            onClick={async () => {
              if (await onSave(lines)) {
                store.clear(key);
                setShow(false);
              }
            }}
          >
            {busy ? "Đang lưu…" : "Lưu phiếu gọi món"}
          </button>
        </fieldset>
      </aside>
    </div>
  );
}
