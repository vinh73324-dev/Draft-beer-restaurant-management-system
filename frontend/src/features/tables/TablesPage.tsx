import type { Dispatch, SetStateAction, ReactNode } from "react";
import { labels, type Row } from "../../services/api";
import { Clock, Users, Search } from "lucide-react";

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
}: Props) {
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
              onClick={() => setArea(0)}
            >
              Tất cả
            </button>
            {ws.areas.map((a: Row) => (
              <button
                className={area === a.id ? "active" : ""}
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
            onClick={() => setMine(!mine)}
          >
            <Users size={16} /> Bàn của tôi
          </button>
        </div>
        <div className="table-grid">
          {tables.map((t: Row) => {
            const session = ws.sessions.find((x: Row) =>
              x.tables.some((a: Row) => a.id === t.id),
            );
            return (
              <button
                className={"table-card " + t.status}
                key={t.id}
                aria-label={t.code + ", " + labels[t.status]}
                onClick={() =>
                  session
                    ? pick(session)
                    : open(t.status === "EMPTY" ? "open" : "clean", {
                        table: t,
                      })
                }
              >
                <span className="table-status">
                  <i />
                  {labels[t.status]}
                </span>
                <strong>{t.code}</strong>
                <span>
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
              </button>
            );
          })}
        </div>
        {!tables.length && (
          <p className="empty">
            Không có bàn khớp bộ lọc. Thử chọn khu vực hoặc trạng thái khác.
          </p>
        )}
        <p className="muted floor-foot">
          <Clock size={14} /> Tự làm mới mỗi 8 giây khi không mở hộp thoại.
        </p>
      </section>
    </>
  );
}
