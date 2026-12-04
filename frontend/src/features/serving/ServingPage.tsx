import type { Dispatch, SetStateAction, ReactNode } from "react";
import { labels, type Row } from "../../services/api";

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
  return (
    <>
      {sectionHeader(
        station ? "Phiếu cần chuẩn bị" : "Theo dõi món",
        station
          ? "Cập nhật đúng tiến độ; điều chỉnh đã làm cần được duyệt."
          : "Ưu tiên món sẵn sàng và công việc chưa hoàn tất.",
      )}
      <div className="tabs">
        <button
          className={!status ? "active" : ""}
          onClick={() => setStatus("")}
        >
          Tất cả đang chờ
        </button>
        {["SENT", "PREPARING", "READY"].map((st) => (
          <button
            key={st}
            className={status === st ? "active" : ""}
            onClick={() => setStatus(st)}
          >
            {labels[st]}
          </button>
        ))}
      </div>
      {ws.sessions
        .filter((x: Row) => !waiter || x.assigned_to === u.id)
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
                    <small>Phiên #{x.id}</small>
                  </h2>
                  {waiter && (
                    <button
                      onClick={() => {
                        pick(x);
                        setPage("tables");
                      }}
                    >
                      Xem bàn →
                    </button>
                  )}
                </div>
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
