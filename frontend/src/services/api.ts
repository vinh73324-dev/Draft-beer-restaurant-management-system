export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}
export async function api(path: string, body?: unknown, key?: string) {
  const token = sessionStorage.getItem("hien-token");
  let r: Response;
  try {
    r = await fetch("/api/v1" + path, {
      method: body === undefined ? "GET" : "POST",
      headers: {
        ...(token ? { Authorization: "Bearer " + token } : {}),
        ...(body === undefined
          ? {}
          : {
              "Content-Type": "application/json",
              "Idempotency-Key": key || crypto.randomUUID(),
            }),
      },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError(
      0,
      "Không kết nối được máy chủ. Nội dung chưa được xác nhận lưu.",
    );
  }
  const data = await r
    .json()
    .catch(() => ({ detail: "Máy chủ chưa sẵn sàng. Thử tải lại sau." }));
  if (!r.ok) {
    if (r.status === 401) {
      sessionStorage.removeItem("hien-token");
      window.dispatchEvent(new Event("auth-expired"));
    }
    throw new ApiError(
      r.status,
      typeof data.detail === "string"
        ? data.detail
        : "Kiểm tra lại dữ liệu nhập.",
    );
  }
  return data;
}
export const money = (n: unknown) =>
  new Intl.NumberFormat("vi-VN", {
    style: "currency",
    currency: "VND",
    maximumFractionDigits: 0,
  }).format(Number(n || 0));
export const time = (s: string) =>
  s
    ? new Date(s).toLocaleString("vi-VN", {
        hour: "2-digit",
        minute: "2-digit",
        day: "2-digit",
        month: "2-digit",
      })
    : "—";
export const labels: Record<string, string> = {
  EMPTY: "Bàn trống",
  IN_SERVICE: "Đang phục vụ",
  AWAITING_PAYMENT: "Chờ thu ngân",
  CLEANING: "Chờ dọn",
  DRAFT: "Chưa gửi",
  SENT: "Đã gửi",
  PREPARING: "Đang chuẩn bị",
  READY: "Sẵn sàng",
  SERVED: "Đã phục vụ",
  CANCELLED: "Đã hủy",
  UNAVAILABLE: "Không thể phục vụ",
  PENDING: "Đang chờ",
  CONFIRMED: "Đã xác nhận",
  REJECTED: "Từ chối",
  OPEN: "Cần xử lý",
  RESOLVED: "Đã xử lý",
  ACCEPTED: "Đã tiếp nhận",
  SUPPORT: "Chăm sóc",
  MISSING: "Thiếu món",
  WRONG_ITEM: "Sai món",
  LATE: "Chậm món",
};
export type Row = Record<string, any>;
