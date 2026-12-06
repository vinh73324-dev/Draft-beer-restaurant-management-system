import { useState, type ReactNode } from "react";
import { Search } from "lucide-react";
import { time, type Row } from "../../services/api";
import { normalizeSearch } from "../../services/workspace";
type Props = {
  ws: Row;
  sectionHeader: (title: string, description: string) => ReactNode;
};
export function HistoryPage({ ws, sectionHeader }: Props) {
  const [query, setQuery] = useState("");
  const logs = ws.logs.filter((l: Row) =>
    normalizeSearch(
      [l.actor, l.detail, l.session_id ? "Phiên " + l.session_id : ""].join(
        " ",
      ),
    ).includes(normalizeSearch(query)),
  );
  return (
    <>
      {sectionHeader(
        "Lịch sử thao tác",
        "Tra cứu 100 thao tác gần nhất trong phạm vi được phép.",
      )}
      <section className="panel">
        <div className="queue-toolbar">
          <h2>{logs.length} thao tác</h2>
          <div className="search">
            <Search size={18} />
            <input
              aria-label="Tìm lịch sử"
              placeholder="Tìm người, bàn, nội dung…"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
        </div>
        <div className="history-table">
          {logs.map((l: Row) => (
            <div className="history-row" key={l.id}>
              <time dateTime={l.created_at}>{time(l.created_at)}</time>
              <strong>{l.actor}</strong>
              <span>{l.detail}</span>
              <small>
                {l.session_id ? "Phiên #" + l.session_id : "Trong ca"}
              </small>
            </div>
          ))}
        </div>
        {!logs.length && (
          <p className="empty">Không có thao tác phù hợp với tìm kiếm.</p>
        )}
      </section>
    </>
  );
}
