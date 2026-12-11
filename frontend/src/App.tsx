import { Badge } from "./components/Badge";
import { Brand } from "./components/Brand";
import { LoginPage } from "./features/auth/LoginPage";
import { TablesPage } from "./features/tables/TablesPage";
import { TableDetailPage } from "./features/tables/TableDetailPage";
import { ServingPage } from "./features/serving/ServingPage";
import { CashierPage } from "./features/payments/CashierPage";
import { HandoversPage } from "./features/handovers/HandoversPage";
import { HistoryPage } from "./features/history/HistoryPage";
import { ReportsPage } from "./features/reports/ReportsPage";
import { ManagementPage } from "./features/management/ManagementPage";
import { roles, roleLabel } from "./services/roles";
import { useEffect, useRef, useState, type FormEvent } from "react";
import {
  LayoutGrid,
  ClipboardList,
  UtensilsCrossed,
  ArrowRightLeft,
  ReceiptText,
  History,
  BarChart3,
  LogOut,
  RefreshCw,
  Check,
  Settings2,
} from "lucide-react";
import { api, ApiError, money, time, Row } from "./services/api";
import { OperationDialog } from "./components/OperationDialog";

import { useCart } from "./features/menu/cart";
import { normalizeSearch } from "./services/workspace";
import "./styles.css";
export default function App() {
  const [managementEditing, setManagementEditing] = useState(false);
  const [ws, setWs] = useState<Row | null>(null),
    [page, setPage] = useState("tables"),
    [selected, setSelected] = useState(0),
    [area, setArea] = useState(0),
    [query, setQuery] = useState(""),
    [status, setStatus] = useState(""),
    [servingStatus, setServingStatus] = useState(""),
    [mine, setMine] = useState(false),
    [tab, setTab] = useState("details");
  const [loginError, setLoginError] = useState(""),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [busy, setBusy] = useState(false),
    [stale, setStale] = useState(false),
    [loading, setLoading] = useState(true),
    [refreshing, setRefreshing] = useState(false),
    [dialog, setDialog] = useState<Row | null>(null),
    [formError, setFormError] = useState(""),
    [report, setReport] = useState<Row | null>(null);
  const running = useRef(false),
    generation = useRef(0),
    requestSequence = useRef(0),
    currentAccount = useRef<number | null>(null),
    mutationKey = useRef<string | null>(null);
  const s = ws?.sessions.find((x: Row) => x.id === selected),
    u = ws?.user;
  const reset = () => {
    generation.current++;
    currentAccount.current = null;
    setWs(null);
    setDialog(null);
    setSelected(0);
    setReport(null);
    setError("");
    setNotice("");
    setFormError("");
    setStale(false);
    setStatus("");
    setServingStatus("");
    setQuery("");
    setArea(0);
    setMine(false);
    setRefreshing(false);
    mutationKey.current = null;
    useCart.getState().clearAll();
    setLoading(false);
  };
  async function load() {
    const g = generation.current,
      n = ++requestSequence.current;
    setRefreshing(true);
    try {
      const data = await api("/workspace");
      if (g !== generation.current || n !== requestSequence.current) return;
      const prev = currentAccount.current;
      currentAccount.current = data.user.id;
      setWs(data);
      setStale(false);
      setError("");
      if (prev === null)
        setPage(roles[data.user.role_code]?.home || "unsupported");
    } catch (e) {
      if (g === generation.current && n === requestSequence.current) {
        setStale(true);
        setError((e as Error).message);
      }
    } finally {
      if (g === generation.current && n === requestSequence.current) {
        setLoading(false);
        setRefreshing(false);
      }
    }
  }
  useEffect(() => {
    const expired = () => reset();
    window.addEventListener("auth-expired", expired);
    if (sessionStorage.getItem("hien-token")) void load();
    else setLoading(false);
    return () => window.removeEventListener("auth-expired", expired);
  }, []);
  useEffect(() => {
    if (!ws || dialog || busy || refreshing || managementEditing) return;
    const refreshVisible = () => {
      if (!document.hidden) void load();
    };
    const id = setInterval(refreshVisible, 8000);
    document.addEventListener("visibilitychange", refreshVisible);
    return () => {
      clearInterval(id);
      document.removeEventListener("visibilitychange", refreshVisible);
    };
  }, [!!ws, dialog, busy, refreshing, managementEditing]);
  useEffect(() => {
    if (!notice) return;
    const id = setTimeout(() => setNotice(""), 6000);
    return () => clearTimeout(id);
  }, [notice]);
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "auto" });
  }, [page, selected]);
  async function mutate(path: string, body: Row) {
    if (running.current) return false;
    running.current = true;
    // Keep the same intent key when a response is lost and the user retries.
    mutationKey.current ||= crypto.randomUUID();
    setBusy(true);
    setFormError("");
    setError("");
    try {
      await api(path, body, mutationKey.current || undefined);
      setDialog(null);
      mutationKey.current = null;
      await load();
      setNotice("Đã lưu. Thông tin vừa được cập nhật.");
      return true;
    } catch (e) {
      const err = e as ApiError;
      setFormError(err.message);
      if (!dialog) setError(err.message);
      if (!dialog && (err.status === 0 || err.status >= 500)) setStale(true);
      if (err.status >= 400 && err.status < 500 && err.status !== 409)
        mutationKey.current = null;
      if (err.status === 409) {
        setDialog(null);
        mutationKey.current = null;
        await load();
        setError(err.message + " Hãy mở lại thao tác với dữ liệu mới.");
      }
      return false;
    } finally {
      running.current = false;
      setBusy(false);
    }
  }
  function open(kind: string, data: Row = {}) {
    mutationKey.current = crypto.randomUUID();
    setFormError("");
    setDialog({ kind, ...data });
  }
  function quickAction(path: string, body: Row) {
    if (running.current || stale) return;
    mutationKey.current = crypto.randomUUID();
    void mutate(path, body);
  }
  async function login(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (running.current) return;
    running.current = true;
    setBusy(true);
    setLoginError("");
    try {
      const f = new FormData(e.currentTarget);
      const r = await api("/auth/login", {
        username: f.get("username"),
        password: f.get("password"),
      });
      sessionStorage.setItem("hien-token", r.access_token);
      generation.current++;
      await load();
    } catch (err) {
      sessionStorage.removeItem("hien-token");
      setLoginError((err as Error).message);
    } finally {
      setBusy(false);
      running.current = false;
    }
  }
  if (loading)
    return <main className="boot">Đang tải không gian làm việc…</main>;
  if (!ws)
    return <LoginPage busy={busy} login={login} loginError={loginError} />;
  const mySessions = ws.sessions.filter((x: Row) => x.assigned_to === u.id),
    tables = ws.tables.filter(
      (t: Row) =>
        (!area || t.area_id === area) &&
        (!status || t.status === status) &&
        normalizeSearch(t.code).includes(normalizeSearch(query)) &&
        (!mine ||
          mySessions.some((x: Row) =>
            x.tables.some((a: Row) => a.id === t.id),
          )),
    );
  const waiter = u.role_code === "WAITER",
    station = ["KITCHEN", "BAR"].includes(u.role_code),
    owned = s?.assigned_to === u.id;
  const nav: any[] = waiter
    ? [
        ["tables", "Sơ đồ bàn", LayoutGrid],
        ["serving", "Theo dõi món", UtensilsCrossed],
        ["handovers", "Bàn giao ca", ArrowRightLeft],
        ["reports", "Báo cáo ca", BarChart3],
        ["history", "Lịch sử", History],
      ]
    : station
      ? [
          ["station", "Phiếu cần chuẩn bị", ClipboardList],
          ["history", "Lịch sử", History],
        ]
      : u.role_code === "MANAGER"
        ? [
            ["management", "Quản lý", Settings2],
            ["reports", "Báo cáo", BarChart3],
            ["history", "Lịch sử", History],
          ]
        : [
            ["cashier", "Yêu cầu thanh toán", ReceiptText],
            ["reports", "Báo cáo", BarChart3],
            ["history", "Lịch sử", History],
          ];
  const pick = (x: Row) => {
    setSelected(x.id);
    setTab("details");
  };
  const sectionHeader = (title: string, desc: string) => (
    <div className="section-head">
      <div>
        <span className="eyebrow">{roleLabel(u.role_code)}</span>
        <h1 tabIndex={-1}>{title}</h1>
        <p>{desc}</p>
      </div>
    </div>
  );
  const itemRow = (i: Row, session: Row) => (
    <div className="item-row" key={i.id}>
      <div>
        <strong>{i.name}</strong>
        <small>
          {i.qty} {i.unit} · {i.station === "BAR" ? "Quầy bia" : "Bếp"} · Lượt #
          {i.order_id}
        </small>
        {i.note && <p className="note">{i.note}</p>}
        {i.pending_qty !== null && (
          <p className="warning">
            Chờ duyệt điều chỉnh:{" "}
            {i.pending_qty === 0 ? "hủy món" : i.pending_qty + " " + i.unit} ·{" "}
            {i.pending_reason}
          </p>
        )}
      </div>
      <div className="item-right">
        <Badge status={i.status} />
        {!station && <strong>{money(Number(i.unit_price) * i.qty)}</strong>}
        <div className="actions">
          {waiter && session.assigned_to === u.id && i.status === "READY" && (
            <button
              disabled={busy || stale || i.pending_qty !== null}
              onClick={() => open("serve", { item: i, session })}
            >
              Đã giao đủ
            </button>
          )}
          {waiter &&
            session.assigned_to === u.id &&
            !["SERVED", "CANCELLED"].includes(i.status) && (
              <button
                disabled={
                  busy ||
                  stale ||
                  i.pending_qty !== null ||
                  ["PENDING", "CONFIRMED"].includes(session.payment?.status)
                }
                onClick={() => open("change", { item: i, session })}
              >
                Điều chỉnh
              </button>
            )}
          {station && i.station === u.role_code && (
            <>
              {i.pending_qty !== null ? (
                <>
                  <button
                    disabled={busy || stale}
                    onClick={() =>
                      open("prepare", {
                        item: i,
                        session,
                        to: "APPROVE_CHANGE",
                      })
                    }
                  >
                    Duyệt thay đổi
                  </button>
                  <button
                    disabled={busy || stale}
                    onClick={() =>
                      open("prepare", { item: i, session, to: "REJECT_CHANGE" })
                    }
                  >
                    Giữ nguyên
                  </button>
                </>
              ) : (
                <>
                  {["SENT", "PREPARING"].includes(i.status) && (
                    <button
                      className="primary"
                      disabled={busy || stale}
                      onClick={() =>
                        quickAction("/items/" + i.id + "/prepare", {
                          expected_version: session.version,
                          status: i.status === "SENT" ? "PREPARING" : "READY",
                        })
                      }
                    >
                      {i.status === "SENT" ? "Bắt đầu làm" : "Món đã sẵn sàng"}
                    </button>
                  )}
                  {["SENT", "PREPARING"].includes(i.status) && (
                    <button
                      disabled={busy || stale}
                      onClick={() =>
                        open("prepare", { item: i, session, to: "UNAVAILABLE" })
                      }
                    >
                      Báo hết món
                    </button>
                  )}
                </>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
  return (
    <div className="app">
      <a className="skip-link" href="#main-content">
        Đến nội dung chính
      </a>
      <aside className="sidebar">
        <Brand />
        <nav>
          {nav.map(([id, label, Icon]: any) => (
            <button
              key={id}
              className={page === id ? "active" : ""}
              aria-current={page === id ? "page" : undefined}
              disabled={managementEditing || busy}
              onClick={() => {
                setPage(id);
                setSelected(0);
              }}
            >
              <Icon size={19} />
              {label}
            </button>
          ))}
        </nav>
        <details className="role-guide">
          <summary>{roleLabel(u.role_code)}</summary>
          <p>{roles[u.role_code]?.task}</p>
          <small>
            {station
              ? "Chỉ xử lý món tại trạm được giao."
              : u.role_code === "CASHIER"
                ? "Xác nhận khi đã thực nhận tiền."
                : u.role_code === "MANAGER"
                  ? "Không thay thu ngân xác nhận thu tiền."
                  : "Thu ngân xác nhận tiền; bếp/quầy cập nhật chế biến."}
          </small>
        </details>
        {waiter && (
          <div className="shift-card">
            <span className={"dot " + (ws.shift ? "green" : "")} />
            <strong>{ws.shift ? "Đang trong ca" : "Chưa nhận ca"}</strong>
            <p>
              {ws.shift
                ? ws.areas.find((a: Row) => a.id === ws.shift.area_id)?.name
                : "Nhận khu vực trước khi phục vụ."}
            </p>
            <button
              disabled={stale}
              onClick={() =>
                ws.shift
                  ? (setPage("handovers"), setSelected(0))
                  : open("shift")
              }
            >
              {ws.shift ? "Xem bàn giao" : "Nhận ca"}
            </button>
          </div>
        )}
        <div className="account">
          <span className="avatar">{u.name.slice(0, 1)}</span>
          <div>
            <strong>{u.name}</strong>
            <small>{roleLabel(u.role_code)}</small>
          </div>
          <button
            className="icon"
            aria-label="Đăng xuất"
            disabled={busy || managementEditing}
            onClick={async () => {
              await api("/auth/logout", {}).catch(() => {});
              sessionStorage.removeItem("hien-token");
              reset();
            }}
          >
            <LogOut size={18} />
          </button>
        </div>
      </aside>
      <div className="workspace">
        <header>
          <div>
            <span className="header-brand">Nhậu Tự Do</span>
            <b> / {nav.find((n: any) => n[0] === page)?.[1]}</b>
          </div>
          <div className="header-right">
            <small role="status">
              {refreshing ? "Đang cập nhật…" : `Cập nhật ${time(ws.as_of)}`}
            </small>
            {waiter && !ws.shift && (
              <button
                className="mobile-only"
                disabled={stale}
                onClick={() => open("shift")}
              >
                Nhận ca
              </button>
            )}
            <button
              className="icon"
              aria-label="Tải lại"
              onClick={() => void load()}
              disabled={busy || refreshing || managementEditing}
            >
              <RefreshCw size={18} className={refreshing ? "spinning" : ""} />
            </button>
            <button
              className="icon mobile-only"
              aria-label="Đăng xuất"
              disabled={busy || managementEditing}
              onClick={async () => {
                await api("/auth/logout", {}).catch(() => {});
                sessionStorage.removeItem("hien-token");
                reset();
              }}
            >
              <LogOut size={18} />
            </button>
          </div>
        </header>
        <main id="main-content">
          {page === "management" && u.role_code === "MANAGER" && (
            <ManagementPage
              ws={ws}
              locked={busy || stale}
              open={open}
              userId={u.id}
              onEditing={setManagementEditing}
            />
          )}
          {error && (
            <div role="alert" className="error banner">
              {error}
              {stale && " Đang giữ dữ liệu cũ; thao tác tạm khóa."}
              <button onClick={() => void load()}>Tải lại</button>
            </div>
          )}
          {page === "tables" && !s && (
            <TablesPage
              ws={ws}
              area={area}
              setArea={setArea}
              query={query}
              setQuery={setQuery}
              status={status}
              setStatus={setStatus}
              mine={mine}
              setMine={setMine}
              tables={tables}
              pick={pick}
              open={open}
              sectionHeader={sectionHeader}
              busy={busy}
              stale={stale}
              clean={(table) =>
                quickAction("/tables/" + table.id + "/clean", {
                  expected_version: table.version,
                })
              }
            />
          )}
          {page === "tables" && s && (
            <TableDetailPage
              owned={owned}
              ws={ws}
              s={s}
              open={open}
              busy={busy}
              stale={stale}
              itemRow={itemRow}
              tab={tab}
              setTab={setTab}
              mutate={mutate}
              setSelected={setSelected}
            />
          )}
          {(page === "serving" || page === "station") && (
            <ServingPage
              waiter={waiter}
              station={station}
              ws={ws}
              u={u}
              status={servingStatus}
              setStatus={setServingStatus}
              pick={pick}
              sectionHeader={sectionHeader}
              itemRow={itemRow}
              setPage={setPage}
            />
          )}
          {page === "cashier" && (
            <CashierPage
              ws={ws}
              open={open}
              busy={busy}
              stale={stale}
              sectionHeader={sectionHeader}
            />
          )}
          {page === "handovers" && (
            <HandoversPage
              ws={ws}
              u={u}
              open={open}
              busy={busy}
              stale={stale}
              sectionHeader={sectionHeader}
              mySessions={mySessions}
            />
          )}
          {page === "history" && (
            <HistoryPage ws={ws} sectionHeader={sectionHeader} />
          )}
          {page === "reports" && (
            <ReportsPage
              ws={ws}
              sectionHeader={sectionHeader}
              report={report}
              setReport={setReport}
            />
          )}
        </main>
      </div>
      <nav className="mobile-nav">
        {nav.map(([id, label, Icon]: any) => (
          <button
            key={id}
            className={page === id ? "active" : ""}
            aria-current={page === id ? "page" : undefined}
            disabled={managementEditing || busy}
            onClick={() => {
              setPage(id);
              setSelected(0);
            }}
          >
            <Icon size={19} />
            <small>{label}</small>
          </button>
        ))}
      </nav>
      {notice && (
        <div role="status" className="toast">
          <Check size={18} />
          {notice}
          <button
            className="icon"
            aria-label="Đóng thông báo"
            onClick={() => setNotice("")}
          >
            ×
          </button>
        </div>
      )}
      {dialog && (
        <OperationDialog
          dialog={dialog}
          ws={ws}
          u={u}
          mySessions={mySessions}
          busy={busy}
          stale={stale}
          formError={formError}
          setDialog={setDialog}
          mutationKey={mutationKey}
          mutate={mutate}
        />
      )}
    </div>
  );
}
