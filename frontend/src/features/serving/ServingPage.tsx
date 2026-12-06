import type { Dispatch, SetStateAction, ReactNode } from "react";
import { labels, type Row } from "../../services/api";
import { elapsedMinutes, pendingItems } from "../../services/workspace";

type Props = {
  waiter: boolean;
  station: boolean;
  ws: Row;
  u: Row;
  status: string;
  setStatus: Dispatch<SetStateAction<string>>;
  tables: Row[];
  pick: (session: Row) => void;
  sectionHeader: (title: string, description: string) => ReactNode;
  itemRow: (item: Row, session: Row) => ReactNode;
  setPage: Dispatch<SetStateAction<string>>;
};

export function ServingPage({
  waiter,
  station,
  ws,
  u,
  status,
  setStatus,
  tables,
  pick,
  sectionHeader,
  itemRow,
  setPage,
}: Props) {
  const sessions = ws.sessions.filter(
    (s: Row) => !waiter || s.assigned_to === u.id,
  );
  const allItems = sessions.flatMap((s: Row) => pendingItems(s));
  const orderTime = (s: Row) =>
    Math.min(
      ...s.orders
        .filter((o: Row) => o.sent_at)
        .map((o: Row) => Date.parse(o.sent_at)),
      Date.parse(ws.as_of),
    );
  return (
    <>
      {sectionHeader(
        station ? "Phiếu cần chuẩn bị" : "Theo dõi món",
        station
          ? "Cập nhật đúng tiến độ; điều chỉnh đã làm cần được duyệt."
          : "Ưu tiên món sẵn sàng và công việc chưa hoàn tất.",
      )}
      <div className="operational-summary">
        <div>
          <span>Món chờ chuẩn bị</span>
          <strong>
            {allItems.filter((i: Row) => i.status === "SENT").length}
          </strong>
        </div>
        <div>
          <span>Đang chuẩn bị</span>
          <strong>
            {allItems.filter((i: Row) => i.status === "PREPARING").length}
          </strong>
        </div>
        <div>
          <span>Sẵn sàng giao</span>
          <strong>
            {allItems.filter((i: Row) => i.status === "READY").length}
          </strong>
        </div>
        <div>
          <span>Cần điều chỉnh / hết món</span>
          <strong>
            {
              allItems.filter(
                (i: Row) =>
                  i.pending_qty !== null || i.status === "UNAVAILABLE",
              ).length
            }
          </strong>
        </div>
      </div>
      <div className="tabs queue-tabs">
        <button
          className={!status ? "active" : ""}
          aria-pressed={!status}
          onClick={() => setStatus("")}
        >
          Tất cả đang chờ
        </button>
        {["SENT", "PREPARING", "READY", "UNAVAILABLE"].map((st) => (
          <button
            key={st}
            className={status === st ? "active" : ""}
            aria-pressed={status === st}
            onClick={() => setStatus(st)}
          >
            {labels[st]}{" "}
            <span className="tab-count">
              {allItems.filter((i: Row) => i.status === st).length}
            </span>
          </button>
        ))}
      </div>
      {sessions
        .sort((a: Row, b: Row) => orderTime(a) - orderTime(b))
        .map((x: Row) => {
          const its = x.items.filter(
            (i: Row) =>
              !["DRAFT", "SERVED", "CANCELLED"].includes(i.status) &&
              (!status || i.status === status),
          );
          return (
            its.length > 0 && (
              <section className="panel prep-session" key={x.id}>
                <div className="line-between">
                  <h2>
                    {x.tables.map((t: Row) => t.code).join(" + ")}{" "}
                    <small>
                      Phiên #{x.id} · {its.length} dòng món
                    </small>
                  </h2>
                  {waiter && (
                    <button
                      onClick={() => {
                        pick(x);
                        setPage("tables");
                      }}
                    >
                      Xem bàn
                    </button>
                  )}
                </div>
                <p className="queue-age">
                  Lượt gửi đầu cách đây{" "}
                  {elapsedMinutes(
                    new Date(orderTime(x)).toISOString(),
                    ws.as_of,
                  )}{" "}
                  phút · ưu tiên theo thời điểm gửi
                </p>
                {its
                  .sort(
                    (a: Row, b: Row) =>
                      (a.status === "READY" ? -1 : 1) -
                      (b.status === "READY" ? -1 : 1),
                  )
                  .map((i: Row) => itemRow(i, x))}
              </section>
            )
          );
        })}
      {!ws.sessions.some(
        (x: Row) =>
          (!waiter || x.assigned_to === u.id) &&
          x.items.some(
            (i: Row) =>
              !["DRAFT", "SERVED", "CANCELLED"].includes(i.status) &&
              (!status || i.status === status),
          ),
      ) && (
        <p className="empty panel">Không có món cần xử lý trong bộ lọc này.</p>
      )}
    </>
  );
}
