import type { Dispatch, SetStateAction, ReactNode } from "react";
import { api, labels, type Row } from "../../services/api";

type Props = {
  ws: Row;
  status: string;
  tables: Row[];
  sectionHeader: (title: string, description: string) => ReactNode;
  report: Row | null;
  setReport: Dispatch<SetStateAction<Row | null>>;
  setError: Dispatch<SetStateAction<string>>;
};

export function ReportsPage({
  ws,
  status,
  tables,
  sectionHeader,
  report,
  setReport,
  setError,
}: Props) {
  return (
    <>
      {sectionHeader(
        "Báo cáo ca làm",
        "Dữ liệu tổng hợp từ phiên phục vụ, bàn và các yêu cầu thực tế.",
      )}
      <section className="panel">
        <form
          className="report-filters"
          onSubmit={async (e) => {
            e.preventDefault();
            const f = new FormData(e.currentTarget);
            try {
              const params = new URLSearchParams();
              if (f.get("start"))
                params.set(
                  "start",
                  new Date(String(f.get("start"))).toISOString().slice(0, -1),
                );
              if (f.get("end"))
                params.set(
                  "end",
                  new Date(String(f.get("end"))).toISOString().slice(0, -1),
                );
              if (f.get("area")) params.set("area_id", String(f.get("area")));
              setReport(await api("/reports/shift?" + params));
            } catch (err) {
              setError((err as Error).message);
            }
          }}
        >
          <label>
            Từ thời điểm
            <input type="datetime-local" name="start" />
          </label>
          <label>
            Đến thời điểm
            <input type="datetime-local" name="end" />
          </label>
          <label>
            Khu vực
            <select name="area">
              <option value="">Tất cả được phép</option>
              {ws.areas.map((a: Row) => (
                <option key={a.id} value={a.id}>
                  {a.name}
                </option>
              ))}
            </select>
          </label>
          <button className="primary">Xem báo cáo</button>
        </form>
      </section>
      {report && (
        <section className="panel">
          <div className="section-head">
            <h2>Kết quả trong khoảng đã chọn</h2>
            <button
              onClick={() => {
                const blob = new Blob(
                  [
                    "\ufeffMã phiên,Số khách,Trạng thái\n" +
                      report.sessions
                        .map((x: Row) =>
                          [x.id, x.guest_count, x.status].join(","),
                        )
                        .join("\n"),
                  ],
                  { type: "text/csv;charset=utf-8" },
                );
                const url = URL.createObjectURL(blob),
                  a = document.createElement("a");
                a.href = url;
                a.download = "bao-cao-ca.csv";
                a.click();
                URL.revokeObjectURL(url);
              }}
            >
              Xuất CSV chi tiết
            </button>
          </div>
          <div className="report-numbers">
            <div>
              <small>Phiên phục vụ</small>
              <strong>{report.session_count}</strong>
            </div>
            <div>
              <small>Lượt khách</small>
              <strong>{report.guest_count}</strong>
            </div>
            <div>
              <small>Yêu cầu còn mở</small>
              <strong>{report.open_tasks}</strong>
            </div>
          </div>
          <h3>Trạng thái bàn hiện tại</h3>
          {Object.entries(report.table_status).map(([k, v]: any) => (
            <div className="bar-row" key={k}>
              <span>{labels[k]}</span>
              <div>
                <i
                  style={{
                    width: `${(Number(v) / Math.max(ws.tables.length, 1)) * 100}%`,
                  }}
                />
              </div>
              <b>{v}</b>
            </div>
          ))}
          <p className="note">{report.definition}</p>
          <table>
            <thead>
              <tr>
                <th>Phiên</th>
                <th>Khách</th>
                <th>Trạng thái</th>
              </tr>
            </thead>
            <tbody>
              {report.sessions.map((x: Row) => (
                <tr key={x.id}>
                  <td>#{x.id}</td>
                  <td>{x.guest_count}</td>
                  <td>
                    {x.status === "ACTIVE" ? "Đang phục vụ" : "Đã kết thúc"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </>
  );
}
