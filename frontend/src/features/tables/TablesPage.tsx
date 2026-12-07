import type { Dispatch, SetStateAction, ReactNode } from "react";
import { labels, type Row } from "../../services/api";
import { Clock, Users, Search, UtensilsCrossed } from "lucide-react";
import { elapsedMinutes, sessionWork } from "../../services/workspace";

type Props = {
  ws: Row;
  area: number;
  setArea: Dispatch<SetStateAction<number>>;
  query: string;
  setQuery: Dispatch<SetStateAction<string>>;
  status: string;
  setStatus: Dispatch<SetStateAction<string>>;
  mine: boolean;
  setMine: Dispatch<SetStateAction<boolean>>;
  tables: Row[];
  pick: (session: Row) => void;
  open: (kind: string, data?: Row) => void;
  sectionHeader: (title: string, description: string) => ReactNode;
  busy: boolean;
  stale: boolean;
  clean: (table: Row) => void;
};

export function TablesPage({
  ws,
  area,
  setArea,
  query,
  setQuery,
  status,
  setStatus,
  mine,
  setMine,
  tables,
  pick,
  open,
  sectionHeader,
  busy,
  stale,
  clean,
}: Props) {
  const sessionsByTable = new Map<number, Row>();
  for (const session of ws.sessions) {
    for (const table of session.tables) sessionsByTable.set(table.id, session);
  }
  const clearFilters = () => {
    setArea(0);
    setStatus("");
    setQuery("");
    setMine(false);
  };
  return (
    <>
      {sectionHeader(
        "Sơ đồ bàn",
        "Nắm từng trạng thái, sẵn sàng cho lượt khách tiếp theo.",
      )}
      <div className="table-summary">
        {["EMPTY", "IN_SERVICE", "AWAITING_PAYMENT", "CLEANING"].map((st) => (
          <button
            key={st}
            className={status === st ? "chosen" : ""}
            aria-pressed={status === st}
            onClick={() => setStatus(status === st ? "" : st)}
          >
            <span>
              <i className={"status-dot " + st} />
              {labels[st]}
            </span>
            <strong>
              {String(
                ws.tables.filter((t: Row) => t.status === st).length,
              ).padStart(2, "0")}
            </strong>
          </button>
        ))}
      </div>
      <section className="floor panel">
        <div className="floor-tools">
          <div className="tabs">
            <button
              className={!area ? "active" : ""}
              aria-pressed={!area}
              onClick={() => setArea(0)}
            >
              Tất cả
            </button>
            {ws.areas.map((a: Row) => (
              <button
                className={area === a.id ? "active" : ""}
                aria-pressed={area === a.id}
                key={a.id}
                onClick={() => setArea(a.id)}
              >
                {a.name}
              </button>
            ))}
          </div>
          <div className="search">
            <Search size={17} />
            <input
              aria-label="Tìm bàn"
              placeholder="Tìm mã bàn…"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
        </div>
        <div className="line-between floor-caption">
          <h2>
            {area
              ? ws.areas.find((a: Row) => a.id === area)?.name
              : "Toàn bộ khu vực"}{" "}
            <small>{tables.length} bàn</small>
          </h2>
          <button
            className={mine ? "selected-filter" : ""}
            aria-pressed={mine}
            onClick={() => setMine(!mine)}
          >
            <Users size={16} /> Bàn của tôi
          </button>
        </div>
        <div className="table-grid">
          {tables.map((t: Row) => {
            const session = sessionsByTable.get(t.id);
            const work = session ? sessionWork(session) : null;
            return (
              <button
                className={"table-card " + t.status}
                key={t.id}
                aria-label={
                  t.code +
                  ", " +
                  labels[t.status] +
                  (t.status === "CLEANING" ? ", xác nhận đã dọn xong" : "")
                }
                disabled={!session && (busy || stale)}
                onClick={() =>
                  session
                    ? pick(session)
                    : t.status === "CLEANING"
                      ? clean(t)
                      : open("open", { table: t })
                }
              >
                <span className="table-status">
                  <i />
                  {labels[t.status]}
                </span>
                <strong>{t.code}</strong>
                <span className="table-capacity">
                  <Users size={14} aria-hidden="true" />
                  {session
                    ? session.guest_count + " khách"
                    : t.capacity + " chỗ"}
                </span>
                <small>
                  {session
                    ? ws.team.find((x: Row) => x.id === session.assigned_to)
                        ?.name
                    : ws.areas.find((a: Row) => a.id === t.area_id)?.name}
                </small>
                {t.status === "CLEANING" && (
                  <span className="table-work">Xác nhận đã dọn xong</span>
                )}
                {session && (
                  <span className="table-elapsed">
                    <Clock size={14} />
                    {elapsedMinutes(session.opened_at, ws.as_of)} phút tại bàn
                  </span>
                )}
                {work && (work.ready > 0 || work.tasks > 0) && (
                  <span className="table-work">
                    <UtensilsCrossed size={14} />
                    {work.ready > 0
                      ? `${work.ready} món sẵn sàng`
                      : `${work.tasks} việc cần xử lý`}
                    {work.ready > 0 && work.tasks > 0
                      ? ` · ${work.tasks} việc`
                      : ""}
                  </span>
                )}
              </button>
            );
          })}
        </div>
        {!tables.length && (
          <div className="empty">
            <h3>Không có bàn khớp bộ lọc</h3>
            <p>Thử khu vực khác hoặc xóa bộ lọc hiện tại.</p>
            <button onClick={clearFilters}>Xóa bộ lọc</button>
          </div>
        )}
        {(!!area || !!status || !!query || mine) && tables.length > 0 && (
          <div className="filter-result">
            <span>
              Đang hiển thị {tables.length} / {ws.tables.length} bàn
            </span>
            <button onClick={clearFilters}>Xóa bộ lọc</button>
          </div>
        )}
        <p className="muted floor-foot">
          <Clock size={14} /> Dữ liệu tự cập nhật khi bạn đang sử dụng.
        </p>
      </section>
    </>
  );
}
