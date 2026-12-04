import { type MutableRefObject } from "react";
import { Modal } from "./Modal";
import { money, labels, Row } from "../services/api";
export function OperationDialog({
  dialog,
  ws,
  u,
  mySessions,
  busy,
  stale,
  formError,
  setDialog,
  mutationKey,
  mutate,
}: {
  dialog: Row;
  ws: Row;
  u: Row;
  mySessions: Row[];
  busy: boolean;
  stale: boolean;
  formError: string;
  setDialog: (value: Row | null) => void;
  mutationKey: MutableRefObject<string | null>;
  mutate: (path: string, body: Row) => Promise<boolean>;
}) {
  return (
    <Modal
      title={titles[dialog.kind] || "Xác nhận thao tác"}
      description={
        descriptions[dialog.kind] ||
        "Kiểm tra thông tin trước khi lưu thay đổi."
      }
      busy={busy}
      onClose={() => {
        if (!busy) {
          setDialog(null);
          mutationKey.current = null;
        }
      }}
    >
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const f = new FormData(e.currentTarget),
            d = dialog,
            ss = d.session;
          let path = "",
            body: Row = {};
          const v = { expected_version: ss?.version };
          switch (d.kind) {
            case "shift":
              path = "/shifts/receive";
              body = { area_id: Number(f.get("area")) };
              break;
            case "open":
              path = "/tables/" + d.table.id + "/open";
              body = {
                expected_version: d.table.version,
                guest_count: Number(f.get("guests")),
                note: f.get("note"),
              };
              break;
            case "clean":
              path = "/tables/" + d.table.id + "/clean";
              body = { expected_version: d.table.version };
              break;
            case "transfer": {
              const t = ws.tables.find(
                (x: Row) => x.id === Number(f.get("target")),
              );
              path = "/sessions/" + ss.id + "/transfer";
              body = {
                ...v,
                target_table_id: t.id,
                target_version: t.version,
              };
              break;
            }
            case "merge": {
              const t = ws.sessions.find(
                (x: Row) => x.id === Number(f.get("target")),
              );
              path = "/sessions/" + ss.id + "/merge";
              body = {
                ...v,
                target_session_id: t.id,
                target_version: t.version,
              };
              break;
            }
            case "send":
              path = "/orders/" + d.order.id + "/send";
              body = v;
              break;
            case "change":
              path = "/items/" + d.item.id + "/change";
              body = {
                ...v,
                qty: Number(f.get("qty")),
                reason: f.get("reason"),
              };
              break;
            case "prepare":
              path = "/items/" + d.item.id + "/prepare";
              body = { ...v, status: d.to, reason: f.get("reason") || "" };
              break;
            case "serve":
              path = "/items/" + d.item.id + "/serve";
              body = v;
              break;
            case "task":
              path = "/sessions/" + ss.id + "/tasks";
              body = {
                ...v,
                kind: f.get("kind"),
                description: f.get("description"),
                item_id: f.get("item") ? Number(f.get("item")) : null,
                affected_qty: Number(f.get("qty")),
              };
              break;
            case "resolve":
              path = "/tasks/" + d.task.id + "/resolve";
              body = { ...v, resolution: f.get("reason") };
              break;
            case "payment":
              path = "/sessions/" + ss.id + "/payment-request";
              body = v;
              break;
            case "cancel-payment":
              path = "/sessions/" + ss.id + "/cancel-payment";
              body = { ...v, reason: f.get("reason") };
              break;
            case "close":
              path = "/sessions/" + ss.id + "/close";
              body = { ...v, guests_left: f.get("left") === "on" };
              break;
            case "review":
              path = "/payments/" + ss.payment.id + "/review";
              body = {
                ...v,
                approve: d.approve,
                amount: Number(f.get("amount") || 0),
                method: f.get("method") || "",
                reference: f.get("reference") || "",
                reason: f.get("reason") || "",
              };
              break;
            case "handover":
              path = "/handovers";
              body = {
                recipient_id: Number(f.get("recipient")),
                note: f.get("note"),
              };
              break;
            case "accept":
              path = "/handovers/" + d.handover.id + "/accept";
              break;
            case "cancel-handover":
              path = "/handovers/" + d.handover.id + "/cancel";
              break;
          }
          void mutate(path, body);
        }}
      >
        <fieldset disabled={busy || stale}>
          {dialog.kind === "shift" && (
            <label>
              Khu vực nhận ca
              <select name="area" required autoFocus>
                {ws.areas.map((a: Row) => (
                  <option key={a.id} value={a.id}>
                    {a.name}
                  </option>
                ))}
              </select>
            </label>
          )}
          {dialog.kind === "open" && (
            <>
              <p className="note">
                {dialog.table.code} · Tối đa {dialog.table.capacity} khách
              </p>
              <label>
                Số khách
                <input
                  name="guests"
                  type="number"
                  min={1}
                  max={dialog.table.capacity}
                  defaultValue={2}
                  required
                  autoFocus
                />
              </label>
              <label>
                Lưu ý phục vụ
                <textarea
                  name="note"
                  maxLength={500}
                  placeholder="Ví dụ: cần ghế trẻ em, thêm cốc…"
                />
              </label>
            </>
          )}
          {dialog.kind === "clean" && (
            <p>
              Đã vệ sinh và chuẩn bị đủ vật dụng cho {dialog.table.code}. Bàn sẽ
              trở lại trạng thái trống.
            </p>
          )}
          {dialog.kind === "transfer" && (
            <label>
              Bàn đích còn trống
              <select name="target" required autoFocus>
                <option value="">Chọn bàn đủ chỗ…</option>
                {ws.tables
                  .filter(
                    (t: Row) =>
                      t.status === "EMPTY" &&
                      t.capacity >= dialog.session.guest_count,
                  )
                  .map((t: Row) => (
                    <option key={t.id} value={t.id}>
                      {t.code} · {t.capacity} chỗ
                    </option>
                  ))}
              </select>
              <small>
                Bàn nguồn chuyển chờ dọn; giữ toàn bộ phiếu gọi món.
              </small>
            </label>
          )}
          {dialog.kind === "merge" && (
            <label>
              Phiên đích
              <select name="target" required autoFocus>
                <option value="">Chọn phiên đang phục vụ…</option>
                {mySessions
                  .filter(
                    (x: Row) =>
                      x.id !== dialog.session.id &&
                      !["PENDING", "CONFIRMED"].includes(x.payment?.status),
                  )
                  .map((x: Row) => (
                    <option key={x.id} value={x.id}>
                      {x.tables.map((t: Row) => t.code).join(" + ")} ·{" "}
                      {x.guest_count} khách
                    </option>
                  ))}
              </select>
              <small>
                Giữ các bàn vật lý, chuyển phiếu và việc còn chờ về phiên đích.
              </small>
            </label>
          )}
          {dialog.kind === "send" && (
            <p>
              Gửi lượt #{dialog.order.id}. Món ăn đến bếp, đồ uống đến quầy. Các
              món đã gửi không được gửi trùng.
            </p>
          )}
          {dialog.kind === "change" && (
            <>
              <p>
                {dialog.item.name} · {labels[dialog.item.status]}
              </p>
              <label>
                Số lượng sau điều chỉnh
                <input
                  name="qty"
                  type="number"
                  min={0}
                  max={100}
                  defaultValue={dialog.item.qty}
                  required
                  autoFocus
                />
                <small>
                  Nhập 0 để yêu cầu hủy. Món đang làm/sẵn sàng cần bếp hoặc quầy
                  duyệt.
                </small>
              </label>
              <label>
                Lý do
                <textarea
                  name="reason"
                  minLength={3}
                  maxLength={500}
                  required
                />
              </label>
            </>
          )}
          {dialog.kind === "prepare" && (
            <>
              <p>
                {dialog.item.qty} {dialog.item.unit} {dialog.item.name} →{" "}
                {labels[dialog.to] || dialog.to}
              </p>
              {dialog.to === "UNAVAILABLE" && (
                <label>
                  Lý do không thể phục vụ
                  <textarea
                    name="reason"
                    minLength={3}
                    maxLength={500}
                    required
                    autoFocus
                  />
                </label>
              )}
            </>
          )}
          {dialog.kind === "serve" && (
            <p>
              Xác nhận đã mang đủ {dialog.item.qty} {dialog.item.unit}{" "}
              {dialog.item.name} đến đúng bàn. Nếu sai hoặc thiếu, hãy ghi nhận
              sự cố.
            </p>
          )}
          {dialog.kind === "task" && (
            <>
              <label>
                Loại yêu cầu
                <select name="kind" autoFocus>
                  {[
                    "SUPPORT",
                    "MISSING",
                    "WRONG_ITEM",
                    "LATE",
                    "UNAVAILABLE",
                  ].map((k) => (
                    <option key={k} value={k}>
                      {labels[k]}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Món liên quan
                <select name="item">
                  <option value="">Cấp phiên / không có món cụ thể</option>
                  {dialog.session.items.map((i: Row) => (
                    <option key={i.id} value={i.id}>
                      #{i.id} · {i.name}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Số lượng ảnh hưởng
                <input
                  name="qty"
                  type="number"
                  min={1}
                  max={100}
                  defaultValue={1}
                  required
                />
              </label>
              <label>
                Mô tả việc cần xử lý
                <textarea
                  name="description"
                  minLength={3}
                  maxLength={500}
                  required
                />
              </label>
            </>
          )}
          {["resolve", "cancel-payment"].includes(dialog.kind) && (
            <label>
              {dialog.kind === "resolve"
                ? "Kết quả đã xử lý"
                : "Lý do hủy yêu cầu"}
              <textarea
                name="reason"
                minLength={3}
                maxLength={500}
                required
                autoFocus
              />
            </label>
          )}
          {dialog.kind === "payment" && (
            <>
              <p>
                Tạm tính hiện tại:{" "}
                <strong>{money(dialog.session.total)}</strong>
              </p>
              <p>
                Hệ thống kiểm tra món và yêu cầu còn chờ trước khi gửi. Sau khi
                gửi, phiên khóa điều chỉnh cho đến khi hủy yêu cầu.
              </p>
            </>
          )}
          {dialog.kind === "close" && (
            <label className="checkbox">
              <input name="left" type="checkbox" required />
              Tôi đã kiểm tra khách rời bàn; chuyển bàn sang chờ dọn.
            </label>
          )}
          {dialog.kind === "review" &&
            (dialog.approve ? (
              <>
                <p>
                  Yêu cầu #{dialog.session.payment.id} ·{" "}
                  {money(dialog.session.payment.amount)}
                </p>
                <label>
                  Số tiền đã thu
                  <input
                    name="amount"
                    type="number"
                    min={0}
                    defaultValue={dialog.session.payment.amount}
                    required
                    autoFocus
                  />
                </label>
                <label>
                  Phương thức
                  <select name="method">
                    <option value="CASH">Tiền mặt</option>
                    <option value="TRANSFER">Chuyển khoản đã đối chiếu</option>
                  </select>
                </label>
                <label>
                  Tham chiếu (nếu có)
                  <input name="reference" maxLength={100} />
                </label>
                <label className="checkbox">
                  <input type="checkbox" required />
                  Đã đối chiếu và thực tế nhận đủ tiền.
                </label>
              </>
            ) : (
              <label>
                Lý do từ chối
                <textarea name="reason" minLength={3} required autoFocus />
              </label>
            ))}
          {dialog.kind === "handover" && (
            <>
              <label>
                Người nhận
                <select name="recipient" required autoFocus>
                  <option value="">Chọn nhân viên…</option>
                  {ws.team
                    .filter((x: Row) => x.id !== u.id)
                    .map((x: Row) => (
                      <option key={x.id} value={x.id}>
                        {x.name}
                      </option>
                    ))}
                </select>
              </label>
              <label>
                Việc cần lưu ý
                <textarea name="note" minLength={3} maxLength={1000} required />
              </label>
              <div className="handover-preview">
                <h3>{mySessions.length} phiên sẽ bàn giao</h3>
                {mySessions.map((x: Row) => (
                  <p key={x.id}>
                    <strong>
                      {x.tables.map((t: Row) => t.code).join(" + ")}
                    </strong>{" "}
                    · {x.guest_count} khách ·{" "}
                    {x.tasks.filter((t: Row) => t.status === "OPEN").length} yêu
                    cầu chờ
                  </p>
                ))}
              </div>
            </>
          )}
          {dialog.kind === "accept" && (
            <p>
              Tiếp nhận toàn bộ phiên và công việc trong phiếu #
              {dialog.handover.id}. Dữ liệu được kiểm tra lại; nếu thay đổi, cần
              người giao gửi bản mới.
            </p>
          )}
          {dialog.kind === "cancel-handover" && (
            <p>
              Hủy bản bàn giao chưa được tiếp nhận; trách nhiệm các phiên vẫn
              thuộc người giao.
            </p>
          )}
          {formError && (
            <p className="error" role="alert">
              {formError}
            </p>
          )}
          <div className="modal-actions">
            <button
              type="button"
              onClick={() => {
                setDialog(null);
                mutationKey.current = null;
              }}
            >
              Quay lại
            </button>
            <button className="primary">
              {busy ? "Đang lưu…" : submitLabels[dialog.kind] || "Xác nhận"}
            </button>
          </div>
        </fieldset>
      </form>
    </Modal>
  );
}
const titles: Record<string, string> = {
  shift: "Nhận ca làm việc",
  open: "Đón khách & mở bàn",
  clean: "Xác nhận bàn đã sẵn sàng",
  transfer: "Chuyển bàn",
  merge: "Gộp hai phiên phục vụ",
  send: "Gửi phiếu gọi món",
  change: "Điều chỉnh món",
  prepare: "Cập nhật chuẩn bị món",
  serve: "Xác nhận đã phục vụ",
  task: "Ghi nhận chăm sóc / sự cố",
  resolve: "Lưu kết quả xử lý",
  payment: "Gửi yêu cầu thanh toán",
  "cancel-payment": "Hủy yêu cầu chờ",
  close: "Kết thúc phục vụ",
  review: "Đối soát thanh toán",
  handover: "Bàn giao công việc trong ca",
  accept: "Xác nhận tiếp nhận",
  "cancel-handover": "Hủy bàn giao",
};
const descriptions: Record<string, string> = {
  open: "Tạo phiên mới cho lượt khách tại bàn.",
  transfer: "Kiểm tra bàn đích trước khi đổi vị trí.",
  merge: "Hợp nhất công việc và phiếu gọi; giữ lịch sử nguồn.",
  handover: "Chỉ chuyển trách nhiệm khi người nhận xác nhận.",
  review: "Thao tác dành cho thu ngân. Kiểm tra đúng số tiền và tạm tính.",
};
const submitLabels: Record<string, string> = {
  open: "Mở bàn",
  shift: "Nhận ca",
  send: "Gửi đến bếp/quầy",
  handover: "Gửi bàn giao",
  accept: "Tiếp nhận toàn bộ",
  payment: "Gửi thu ngân",
  close: "Kết thúc & chờ dọn",
  clean: "Đã dọn xong",
  task: "Lưu yêu cầu",
  resolve: "Lưu kết quả",
};
