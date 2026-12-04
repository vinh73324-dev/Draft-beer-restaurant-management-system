# Bản đồ module và trách nhiệm

Tách theo nghiệp vụ; frontend/backend cùng tên module để dễ tìm. Không tách thành ba ứng dụng hoặc ba database theo tên thành viên. Phân công dưới đây là ranh giới việc nhóm, không phải ghi nhận tác giả Git thay cho người thực hiện.

| Module | Domain | Service | Router | Giao diện | UC |
|---|---|---|---|---|---|
| Tài khoản | staff.py | infrastructure/security.py | auth.py | features/auth/LoginPage.tsx | 01 |
| Ca/khu vực | staff.py | shifts.py | tables.py | App và hộp thoại nhận ca | 02 |
| Bàn/phiên | tables.py | tables.py | tables.py | features/tables/ | 03–06, 20–22 |
| Thực đơn/order | menu.py, orders.py | orders.py | orders.py + snapshot workspace | features/menu/ | 07–10, 13–14 |
| Phục vụ/sự cố | orders.py, incidents.py | serving.py | serving.py | features/serving/ + chi tiết bàn | 11–12, 15, 24 |
| Thanh toán | payments.py | payments.py | payments.py | features/payments/ + tạm tính tại bàn | 16–19 |
| Bàn giao | handovers.py, staff.py | handovers.py | handovers.py | features/handovers/ | 23 |
| Snapshot/báo cáo/lịch sử | Dùng entity chung | common.py (serializer/quy tắc dùng chung) | workspace.py, reports.py | features/reports/, history/ | xuyên suốt + mở rộng báo cáo |

Domain ở `backend/app/domain/`; các service trong `backend/app/application/services/`; router trong `backend/app/presentation/api/v1/endpoints/`. Repository helper và transaction dùng chung để chuyển/gộp/order/payment không tạo các DB session tách biệt.

## Phần chung có chủ đích

- `models.py` tổng hợp entity cho Alembic, seed, tools và code cũ; không chứa tất cả định nghĩa nữa.
- `services/__init__.py` xuất lại API hàm; implementation ở từng module. Endpoint snapshot gọi repository helpers trực tiếp cho read model, không dùng service facade để giấu SQL.
- `common.py`: quyền, kiểm phiên, version, tổng tiền/serializer, điều kiện món còn chờ và idempotency; không tự commit.
- `OperationDialog.tsx`: những form nhỏ theo cùng mẫu loading/focus/lỗi. Form vẫn ở một bộ điều phối dùng chung để không lặp khung dialog. Có thể tách tiếp khi một form lớn hơn.
- `App.tsx`: đăng nhập/snapshot, chống response cũ, navigation và callback. Màn hình đã tách thành component độc lập, không dồn JSX trang vào App.
- `features/menu/cart.ts`: nháp theo user:session, sessionStorage, xóa khi logout; không phải bảng domain.

## Khi thay đổi một chức năng

1. Đối chiếu UC/NV và decisions.md; cập nhật bảng truy vết nếu thay quy tắc.
2. Chọn entity/service đúng module; transaction do adapter chung quản lý, không commit giữa luồng.
3. Cập nhật DTO/schema và router tương ứng nếu hợp đồng đổi.
4. Sửa màn hình tại features cùng tên; dùng services/api.ts cho Bearer/idempotency/lỗi.
5. Chạy test nghiệp vụ liên quan, typecheck/build và cập nhật sơ đồ/API nếu cần. Không tạo bảng phụ hoặc API thứ hai cho cùng nghiệp vụ.
