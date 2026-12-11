"""Vai trò nghiệp vụ và trạm làm việc; không thay đổi mã quyền đã lưu."""

ROLES = {
    "WAITER": ("Nhân viên phục vụ", None),
    "CASHIER": ("Thu ngân", None),
    "KITCHEN": ("Nhân viên chế biến", "Bếp"),
    "BAR": ("Nhân viên chế biến", "Quầy đồ uống"),
    "MANAGER": ("Quản lý", None),
}
