import type { ReactNode } from "react";
import { time, type Row } from "../../services/api";

type Props = {
  ws: Row;
  sectionHeader: (title: string, description: string) => ReactNode;
};

export function HistoryPage({ ws, sectionHeader }: Props) {
  return (
    <>
      {sectionHeader(
        "Lịch sử thao tác",
        "Tra lại người thực hiện, thời điểm và nội dung thay đổi.",
      )}
      <section className="panel">
        <div className="history-table">
          {ws.logs.map((l: Row) => (
            <div className="history-row" key={l.id}>
              <time>{time(l.created_at)}</time>
              <strong>{l.actor}</strong>
              <span>{l.detail}</span>
              <small>{l.session_id ? "Phiên #" + l.session_id : ""}</small>
            </div>
          ))}
        </div>
      </section>
    </>
  );
}
