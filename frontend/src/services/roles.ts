export const roles: Record<
  string,
  { name: string; station?: string; home: string; task: string }
> = {
  WAITER: {
    name: "Nhân viên phục vụ",
    home: "tables",
    task: "Đón khách, gọi món và theo dõi bàn được phân công.",
  },
  CASHIER: {
    name: "Thu ngân",
    home: "cashier",
    task: "Đối chiếu tạm tính và xác nhận số tiền thực nhận.",
  },
  KITCHEN: {
    name: "Nhân viên chế biến",
    station: "Bếp",
    home: "station",
    task: "Chuẩn bị món ăn, cập nhật tiến độ và báo món không thể phục vụ.",
  },
  BAR: {
    name: "Nhân viên chế biến",
    station: "Quầy đồ uống",
    home: "station",
    task: "Chuẩn bị đồ uống và cập nhật tiến độ cho nhân viên phục vụ.",
  },
  MANAGER: {
    name: "Quản lý",
    home: "management",
    task: "Theo dõi vận hành, quản lý thực đơn, bàn và phân công nhân viên.",
  },
};

export function roleLabel(code: string) {
  const role = roles[code];
  return role
    ? [role.name, role.station].filter(Boolean).join(" · ")
    : "Chưa phân quyền";
}
