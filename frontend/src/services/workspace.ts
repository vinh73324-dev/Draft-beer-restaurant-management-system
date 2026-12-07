import type { Row } from "./api";

export const normalizeSearch = (text: string) =>
  text
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/đ/g, "d")
    .trim();

export function pendingItems(session: Row): Row[] {
  return session.items.filter(
    (item: Row) => !["DRAFT", "SERVED", "CANCELLED"].includes(item.status),
  );
}

export function pendingSince(session: Row, asOf: string): string {
  const orderIds = new Set(pendingItems(session).map((item) => item.order_id));
  const times = session.orders
    .filter((order: Row) => orderIds.has(order.id) && order.sent_at)
    .map((order: Row) => Date.parse(order.sent_at))
    .filter(Number.isFinite);
  return times.length ? new Date(Math.min(...times)).toISOString() : asOf;
}

export function sessionWork(session: Row) {
  return {
    ready: session.items.filter((item: Row) => item.status === "READY").length,
    pending: pendingItems(session).length,
    tasks: session.tasks.filter((task: Row) => task.status === "OPEN").length,
  };
}

export function elapsedMinutes(since: string, asOf: string): number {
  const delta = Date.parse(asOf) - Date.parse(since);
  return Number.isFinite(delta) ? Math.max(0, Math.floor(delta / 60000)) : 0;
}

export function csvCell(value: unknown): string {
  let text = String(value ?? "");
  if (/^[=+\-@\t\r]/.test(text)) text = "'" + text;
  return '"' + text.replace(/"/g, '""') + '"';
}
