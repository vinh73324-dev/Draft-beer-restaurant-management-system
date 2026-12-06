import {
  useEffect,
  useRef,
  useState,
  type Dispatch,
  type SetStateAction,
  type ReactNode,
} from "react";
import { Download, BarChart3 } from "lucide-react";
import { api, labels, money, time, type Row } from "../../services/api";
import { csvCell } from "../../services/workspace";

type Props = {
  ws: Row;
  status: string;
  tables: Row[];
  sectionHeader: (title: string, description: string) => ReactNode;
  report: Row | null;
  setReport: Dispatch<SetStateAction<Row | null>>;
  setError: Dispatch<SetStateAction<string>>;
};
function localInput(date: Date) {
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 16);
}
export function ReportsPage({ ws, sectionHeader, report, setReport }: Props) {
  const [start, setStart] = useState(() =>
    localInput(new Date(new Date().setHours(0, 0, 0, 0))),
  );
  const [end, setEnd] = useState(() => localInput(new Date()));
  const [area, setArea] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const active = useRef(true),
    inFlight = useRef(false);
  useEffect(() => {
    active.current = true;
    return () => {
      active.current = false;
    };
  }, []);
  const tableCount = report
    ? Object.values(report.table_status).reduce<number>(
        (a, b) => a + Number(b),
        0,
      )
    : 0;
  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (inFlight.current) return;
    if (!start || !end || new Date(start) > new Date(end)) {
      setError("Thời điểm bắt đầu phải trước hoặc bằng thời điểm kết thúc.");
      return;
    }
    inFlight.current = true;
    setLoading(true);
    setError("");
    try {
      const params = new URLSearchParams({
        start: new Date(start).toISOString(),
        end: new Date(end).toISOString(),
      });
      if (area) params.set("area_id", area);
      const result = await api("/reports/shift?" + params);
      if (active.current) setReport(result);
    } catch (err) {
      if (active.current) setError((err as Error).message);
    } finally {
      inFlight.current = false;
      if (active.current) setLoading(false);
    }
  }
  function download() {
    if (!report) return;
    const rows = [
      [
        "Phiên",
        "Bàn",
        "Mở lúc",
        "Số khách",
        "Trạng thái",
        "Tạm tính (VND)",
        "Đã xác nhận (VND)",
      ],
      ...report.sessions.map((s: Row) => [
        s.id,
        s.tables.join(" + "),
        time(s.opened_at),
        s.guest_count,
        s.status === "ACTIVE" ? "Đang phục vụ" : "Đã kết thúc",
        s.total,
        s.confirmed_amount,
      ]),
    ];
    const blob = new Blob(
      ["\ufeff" + rows.map((row) => row.map(csvCell).join(",")).join("\r\n")],
      { type: "text/csv;charset=utf-8" },
    );
    const url = URL.createObjectURL(blob),
      a = document.createElement("a");
    a.href = url;
    a.download = "bao-cao-ca.csv";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  return (
    <>
      {sectionHeader(
        "Báo cáo ca làm",
        "Theo dõi lượt khách, công việc và số tiền đã được thu ngân xác nhận.",
      )}
      <section className="panel">
        <form className="report-filters" onSubmit={submit} aria-busy={loading}>
          <label>
            Từ thời điểm
            <input
              type="datetime-local"
              value={start}
              onChange={(e) => setStart(e.target.value)}
              required
              disabled={loading}
            />
          </label>
          <label>
            Đến thời điểm
            <input
              type="datetime-local"
              value={end}
              onChange={(e) => setEnd(e.target.value)}
              required
              disabled={loading}
            />
          </label>
          <label>
            Khu vực
            <select
              value={area}
              onChange={(e) => setArea(e.target.value)}
              disabled={loading}
            >
              <option value="">Tất cả được phép</option>
              {ws.areas.map((a: Row) => (
                <option key={a.id} value={a.id}>
                  {a.name}
                </option>
              ))}
            </select>
          </label>
          <button className="primary" disabled={loading}>
            <BarChart3 size={18} />
            {loading ? "Đang tổng hợp…" : "Xem báo cáo"}
          </button>
        </form>
        <p className="muted">
          Nhập giờ địa phương trên thiết bị. Kết quả bên dưới chỉ thay đổi sau
          khi xem báo cáo thành công.
        </p>
        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}
      </section>
      {report ? (
        <section className="panel report-result" aria-busy={loading}>
          <div className="section-head">
            <div>
              <h2>Kết quả tổng hợp</h2>
              <p>
                {time(report.start)} – {time(report.end)}
              </p>
            </div>
            <button onClick={download} disabled={loading}>
              <Download size={17} />
              Xuất CSV
            </button>
          </div>
          <div className="operational-summary">
            <div>
              <span>Phiên phục vụ</span>
              <strong>{report.session_count}</strong>
            </div>
            <div>
              <span>Lượt khách</span>
              <strong>{report.guest_count}</strong>
            </div>
            <div>
              <span>Yêu cầu còn mở</span>
              <strong>{report.open_tasks}</strong>
            </div>
            <div>
              <span>Tiền đã xác nhận</span>
              <strong className="money-stat">
                {money(report.confirmed_amount)}
              </strong>
            </div>
          </div>
          <h3>Trạng thái bàn hiện tại · {tableCount} bàn</h3>
          {Object.entries(report.table_status).map(([key, count]) => (
            <div className="bar-row" key={key}>
              <span>{labels[key]}</span>
              <div>
                <i
                  style={{
                    width: `${(Number(count) / Math.max(tableCount, 1)) * 100}%`,
                  }}
                />
              </div>
              <b>{String(count)}</b>
            </div>
          ))}
          <p className="note">{report.definition}</p>
          {report.sessions.length ? (
            <div className="data-table">
              <table>
                <thead>
                  <tr>
                    <th>Phiên / Bàn</th>
                    <th>Mở lúc</th>
                    <th>Khách</th>
                    <th>Trạng thái</th>
                    <th>Tạm tính</th>
                    <th>Đã xác nhận</th>
                  </tr>
                </thead>
                <tbody>
                  {report.sessions.map((s: Row) => (
                    <tr key={s.id}>
                      <td>
                        <strong>#{s.id}</strong>
                        <small>{s.tables.join(" + ")}</small>
                      </td>
                      <td>{time(s.opened_at)}</td>
                      <td>{s.guest_count}</td>
                      <td>
                        {s.status === "ACTIVE" ? "Đang phục vụ" : "Đã kết thúc"}
                      </td>
                      <td>{money(s.total)}</td>
                      <td>{money(s.confirmed_amount)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="empty">
              Không có phiên phục vụ mở trong khoảng đã chọn.
            </p>
          )}
        </section>
      ) : (
        <section className="panel empty">
          <BarChart3 size={32} />
          <h2>Chọn khoảng thời gian để xem báo cáo</h2>
          <p>
            Số liệu lấy từ các phiên phục vụ trong khu vực bạn được phân quyền.
          </p>
        </section>
      )}
    </>
  );
}
