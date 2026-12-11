import { useEffect, useRef, useState, type FormEvent } from "react";
import {
  Search,
  Pencil,
  UtensilsCrossed,
  Users,
  LayoutGrid,
} from "lucide-react";
import {
  api,
  ApiError,
  money,
  labels,
  time,
  type Row,
} from "../../services/api";
import { normalizeSearch } from "../../services/workspace";
import { roles, roleLabel } from "../../services/roles";
import { Modal } from "../../components/Modal";

type Props = {
  ws: Row;
  locked: boolean;
  open: (kind: string, data?: Row) => void;
  userId: number;
  onEditing: (editing: boolean) => void;
};
export function ManagementPage({ ws, locked, open, userId, onEditing }: Props) {
  const [data, setData] = useState<Row | null>(null);
  const [tab, setTab] = useState("menu"),
    [query, setQuery] = useState("");
  const [edit, setEdit] = useState<Row | null>(null),
    [error, setError] = useState("");
  const [notice, setNotice] = useState(""),
    [busy, setBusy] = useState(false);
  const [conflict, setConflict] = useState(false);
  const pending = useRef(false),
    intent = useRef({ body: "", key: "" });
  const fetching = useRef(false);
  const [reloading, setReloading] = useState(false);
  const mounted = useRef(true);
  async function load() {
    if (fetching.current) return;
    fetching.current = true;
    setReloading(true);
    try {
      const next = await api("/management");
      if (mounted.current) {
        setData(next);
        setError("");
      }
    } catch (e) {
      if (mounted.current) setError((e as Error).message);
    } finally {
      fetching.current = false;
      if (mounted.current) setReloading(false);
    }
  }
  useEffect(() => {
    mounted.current = true;
    void load();
    return () => {
      mounted.current = false;
    };
  }, []);
  useEffect(() => {
    onEditing(!!edit || busy);
    return () => onEditing(false);
  }, [!!edit, busy, onEditing]);
  const tasks = ws.sessions.flatMap((session: Row) =>
    session.tasks
      .filter((task: Row) => task.status === "OPEN")
      .map((task: Row) => ({ session, task })),
  );
  function close() {
    setEdit(null);
    setError("");
    setConflict(false);
    if (conflict) void load();
  }
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!edit || pending.current || conflict) return;
    const f = new FormData(event.currentTarget);
    let body: Row;
    if (tab === "menu")
      body = {
        expected_revision: edit.revision,
        name: f.get("name"),
        unit: f.get("unit"),
        category_id: Number(f.get("category_id")),
        price: f.get("price"),
        station: f.get("station"),
        available: f.has("available"),
      };
    else if (tab === "tables")
      body = {
        expected_version: edit.version,
        code: f.get("code"),
        capacity: Number(f.get("capacity")),
        area_id: Number(f.get("area_id")),
      };
    else
      body = {
        expected_revision: edit.revision,
        name: f.get("name"),
        role_code: edit.role_code,
        is_active: f.has("is_active"),
        area_ids: f.getAll("area_ids").map(Number),
      };
    const fingerprint = JSON.stringify(body);
    if (intent.current.body !== fingerprint)
      intent.current = { body: fingerprint, key: crypto.randomUUID() };
    pending.current = true;
    setBusy(true);
    setError("");
    try {
      await api(`/management/${tab}/${edit.id}`, body, intent.current.key);
      if (!mounted.current) return;
      setEdit(null);
      setNotice("Đã lưu thay đổi. Các chứng từ cũ được giữ nguyên.");
      await load();
    } catch (e) {
      if (mounted.current) {
        setError((e as Error).message);
        setConflict((e as ApiError).status === 409);
      }
    } finally {
      pending.current = false;
      if (mounted.current) setBusy(false);
    }
  }
  const tabs = [
    ["menu", "Thực đơn", UtensilsCrossed],
    ["tables", "Bàn & khu vực", LayoutGrid],
    ["staff", "Nhân viên", Users],
  ] as const;
  const visible: Row[] =
    data?.[tab].filter((r: Row) =>
      normalizeSearch(
        [r.name, r.code, r.username].filter(Boolean).join(" "),
      ).includes(normalizeSearch(query)),
    ) || [];
  return (
    <>
      <div className="section-head">
        <div>
          <span className="eyebrow">Quản lý nhà hàng</span>
          <h1 tabIndex={-1}>Vận hành Nhậu Tự Do</h1>
          <p>
            Quản lý danh mục và phân công. Thu tiền vẫn do thu ngân xác nhận.
          </p>
        </div>
      </div>
      <div className="management-overview">
        <div>
          <span>Bàn đang phục vụ</span>
          <strong>
            {data?.tables.filter((t: Row) =>
              ["IN_SERVICE", "AWAITING_PAYMENT"].includes(t.status),
            ).length ?? "—"}
          </strong>
        </div>
        <div>
          <span>Món đang phục vụ</span>
          <strong>
            {data?.menu.filter((m: Row) => m.available).length ?? "—"}
          </strong>
        </div>
        <div>
          <span>Nhân viên hoạt động</span>
          <strong>
            {data?.staff.filter((u: Row) => u.is_active).length ?? "—"}
          </strong>
        </div>
      </div>
      {tasks.length > 0 && (
        <section className="panel management-tasks">
          <div className="section-head">
            <div>
              <h2>{tasks.length} yêu cầu cần xử lý</h2>
              <p>
                Phối hợp với nhân viên tại bàn, ghi kết quả khi đã xử lý thực
                tế.
              </p>
            </div>
          </div>
          {tasks.map(({ session, task }: Row) => (
            <div className="task-row" key={task.id}>
              <div>
                <strong>
                  {session.tables.map((t: Row) => t.code).join(" + ")} ·{" "}
                  {labels[task.kind]}
                </strong>
                <p>{task.description}</p>
                <small className="muted">{time(task.created_at)}</small>
              </div>
              <button
                disabled={locked}
                onClick={() => open("resolve", { session, task })}
              >
                Ghi kết quả xử lý
              </button>
            </div>
          ))}
        </section>
      )}
      <section className="panel">
        <div className="queue-toolbar">
          <div className="tabs">
            {tabs.map(([id, label, Icon]) => (
              <button
                key={id}
                aria-pressed={tab === id}
                className={tab === id ? "active" : ""}
                onClick={() => {
                  setTab(id);
                  setQuery("");
                  setNotice("");
                }}
              >
                <Icon size={17} />
                {label}
              </button>
            ))}
          </div>
          <div className="search">
            <Search size={18} />
            <input
              aria-label="Tìm trong danh mục"
              placeholder="Tìm tên, mã bàn…"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
        </div>
        <div className="catalog-refresh">
          <small className="muted">{visible.length} kết quả</small>
          <button disabled={reloading || busy} onClick={() => void load()}>
            {reloading ? "Đang cập nhật…" : "Cập nhật danh mục"}
          </button>
        </div>
        {notice && (
          <p role="status" className="management-notice">
            {notice}
          </p>
        )}
        {error && !edit && (
          <div role="alert" className="error">
            {error} <button onClick={() => void load()}>Tải lại</button>
          </div>
        )}
        {!data && !error && <p role="status">Đang tải danh mục…</p>}
        <div className="management-list">
          {visible.map((row) => (
            <article className="management-row" key={row.id}>
              <div>
                <strong>{row.name || row.code}</strong>
                <small>
                  {tab === "menu"
                    ? `${row.unit} · ${row.station === "BAR" ? "Quầy đồ uống" : "Bếp"} · ${money(row.price)}`
                    : tab === "tables"
                      ? `${data?.areas.find((a: Row) => a.id === row.area_id)?.name} · ${row.capacity} chỗ`
                      : `${row.username} · ${roleLabel(row.role_code)}`}
                </small>
              </div>
              <span
                className={
                  "catalog-status " +
                  ((
                    tab === "menu"
                      ? row.available
                      : tab === "staff"
                        ? row.is_active
                        : row.status === "EMPTY"
                  )
                    ? "available"
                    : "paused")
                }
              >
                {tab === "menu"
                  ? row.available
                    ? "Còn phục vụ"
                    : "Tạm hết"
                  : tab === "staff"
                    ? row.is_active
                      ? "Hoạt động"
                      : "Đã khóa"
                    : labels[row.status]}
              </span>
              <button
                aria-label={`Chỉnh sửa ${row.name || row.code}`}
                disabled={
                  locked || (tab === "tables" && row.status !== "EMPTY")
                }
                onClick={() => {
                  setEdit({ ...row });
                  setError("");
                  setConflict(false);
                  intent.current = { body: "", key: "" };
                }}
              >
                <Pencil size={16} />
                <span>Chỉnh sửa</span>
              </button>
            </article>
          ))}
        </div>
        {data && !visible.length && (
          <p className="empty">Không có kết quả phù hợp.</p>
        )}
        <p className="catalog-help">
          {tab === "menu"
            ? "Giá mới áp dụng cho lượt gọi mới. Món đã gọi giữ nguyên đơn giá."
            : tab === "tables"
              ? "Chỉ đổi mã, khu vực và sức chứa khi bàn trống."
              : "Bếp và quầy cùng nghiệp vụ chế biến, mỗi tài khoản chỉ xử lý trạm được giao. Đổi quyền sẽ kết thúc phiên đăng nhập cũ."}
        </p>
      </section>
      {edit && data && (
        <Modal
          title={`Chỉnh sửa ${edit.name || edit.code}`}
          description={
            tab === "staff"
              ? "Kiểm tra vai trò và khu vực trước khi lưu. Nhân viên cần bàn giao ca trước khi đổi quyền."
              : "Thay đổi danh mục không sửa các phiếu gọi món đã lưu."
          }
          busy={busy}
          onClose={close}
        >
          <form onSubmit={save}>
            <fieldset disabled={busy || conflict}>
              {tab !== "tables" && (
                <label>
                  Tên {tab === "menu" ? "món" : "nhân viên"}
                  <input
                    name="name"
                    defaultValue={edit.name}
                    maxLength={120}
                    required
                    autoFocus
                  />
                </label>
              )}
              {tab === "menu" && (
                <>
                  <div className="form-pair">
                    <label>
                      Đơn giá (đồng)
                      <input
                        name="price"
                        type="number"
                        min="0"
                        max="999999999999"
                        step="1"
                        defaultValue={edit.price}
                        required
                      />
                    </label>
                    <label>
                      Đơn vị
                      <input
                        name="unit"
                        defaultValue={edit.unit}
                        maxLength={20}
                        required
                      />
                    </label>
                  </div>
                  <label>
                    Nhóm món
                    <select name="category_id" defaultValue={edit.category_id}>
                      {data.categories.map((c: Row) => (
                        <option key={c.id} value={c.id}>
                          {c.name}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Trạm chuẩn bị
                    <select name="station" defaultValue={edit.station}>
                      <option value="KITCHEN">Bếp</option>
                      <option value="BAR">Quầy đồ uống</option>
                    </select>
                  </label>
                  <label className="checkbox">
                    <input
                      name="available"
                      type="checkbox"
                      defaultChecked={edit.available}
                    />
                    Còn phục vụ
                  </label>
                </>
              )}
              {tab === "tables" && (
                <>
                  <label>
                    Mã bàn
                    <input
                      name="code"
                      defaultValue={edit.code}
                      maxLength={20}
                      required
                      autoFocus
                    />
                  </label>
                  <label>
                    Khu vực
                    <select name="area_id" defaultValue={edit.area_id}>
                      {data.areas.map((a: Row) => (
                        <option key={a.id} value={a.id}>
                          {a.name}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Sức chứa
                    <input
                      name="capacity"
                      type="number"
                      min="1"
                      max="100"
                      defaultValue={edit.capacity}
                      required
                    />
                  </label>
                </>
              )}
              {tab === "staff" && (
                <>
                  <label>
                    Vai trò / trạm làm việc
                    <select
                      value={edit.role_code}
                      disabled={edit.id === userId}
                      onChange={(e) =>
                        setEdit({ ...edit, role_code: e.target.value })
                      }
                    >
                      {Object.entries(roles).map(([code]) => (
                        <option key={code} value={code}>
                          {roleLabel(code)}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label className="checkbox">
                    <input
                      name="is_active"
                      type="checkbox"
                      defaultChecked={edit.is_active}
                      disabled={edit.id === userId}
                    />
                    Tài khoản hoạt động
                  </label>
                  {edit.id === userId && (
                    <input type="hidden" name="is_active" value="on" />
                  )}
                  {edit.role_code === "WAITER" && (
                    <fieldset>
                      <legend>Khu vực được phân công</legend>
                      {data.areas.map((a: Row) => (
                        <label key={a.id} className="checkbox">
                          <input
                            type="checkbox"
                            name="area_ids"
                            value={a.id}
                            defaultChecked={edit.area_ids.includes(a.id)}
                          />
                          {a.name}
                        </label>
                      ))}
                    </fieldset>
                  )}
                </>
              )}
            </fieldset>
            {error && (
              <p role="alert" className="error">
                {error}
              </p>
            )}
            {conflict && (
              <p className="warning">
                Đóng hộp thoại, tải lại danh mục rồi mở lại để chỉnh trên dữ
                liệu mới.
              </p>
            )}
            <div className="actions">
              <button type="button" onClick={close} disabled={busy}>
                Hủy
              </button>
              <button className="primary" disabled={busy || conflict}>
                {busy ? "Đang lưu…" : "Lưu thay đổi"}
              </button>
            </div>
          </form>
        </Modal>
      )}
    </>
  );
}
