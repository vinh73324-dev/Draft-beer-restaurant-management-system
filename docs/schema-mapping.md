# Mapping Class nguồn và implementation

| Khái niệm nguồn | Lớp Python / bảng | Vai trò thực tế |
|---|---|---|
| Employee / User | User / users | role_code WAITER, CASHIER, KITCHEN, BAR; password_hash, is_active |
| ShiftAssignment | Shift / shifts + Assignment / area_assignments | ca đang nhận và quyền khu vực lâu dài tách riêng |
| Area | Area / areas | khu vực bàn |
| Table / DiningTable | DiningTable / dining_tables | sức chứa, trạng thái và version |
| TableSession | TableSession / table_sessions | khách, người phụ trách, bill_revision, ACTIVE/CLOSED/MERGED, merged_into |
| SessionTable | SessionTable / session_tables | PK riêng, thời gian link/release; không ghi đè lịch sử |
| SessionHandover | Handover / session_handovers | một phiếu bàn giao cả ca; JSON snapshot nhiều phiên; người nhận xác nhận |
| MenuCategory / MenuItem | cùng tên / menu_categories, menu_items | price DECIMAL; unit, station, available |
| CustomerOrder | CustomerOrder / customer_orders | một lượt gọi; origin_session_id giữ nguồn sau gộp |
| OrderItem | OrderItem / order_items | snapshot tên/đơn vị/giá/station; qty hiệu lực; pending_qty và lý do |
| ItemChange | ItemChange / item_changes | lịch sử before/after, người và giờ |
| PaymentRequest | PaymentRequest / payment_requests | amount, bill_revision, status, reviewer/giờ/phương thức/tham chiếu/lý do |
| ServiceIncident | ServiceTask / service_tasks | loại sự cố hoặc SUPPORT; liên kết phiên/món; affected_qty; OPEN/RESOLVED và kết quả |
| Bảng kỹ thuật thêm | Token, Occupancy, Idempotency, MutationLock, ActionLog | token băm; occupancy unique PK table_id; replay key; khóa ghi; lịch sử |

Các entity nằm trong backend/app/domain/models.py. Catalog schema-1..5.pdf có toàn bộ cột/kiểu/PK/FK; schema.sql là DDL MySQL xuất từ chính metadata. 06-schema-relations.pdf là quan hệ FK vật lý, mũi tên từ cha sang con; merged_into tự tham chiếu được liệt kê trong catalog/DDL, không vẽ vòng tự nối trên overview để giữ dễ đọc.

## Mapping lớp điều phối trong Sequence

| Role trên hình | Implementation |
|---|---|
| TableManagementView | App.tsx phần sơ đồ/chi tiết + OperationDialog.tsx |
| OrderView | Menu.tsx + OperationDialog.tsx + api.ts |
| PaymentView | App.tsx màn hình thu ngân + OperationDialog.tsx |
| HandoverView | App.tsx phần bàn giao + OperationDialog.tsx |
| TableService | các hàm open_table, transfer, merge, close_session, clean_table trong application/services/ |
| OrderService | create_order, send_order, change_item, station_item, serve |
| PaymentService | request_payment, cancel_payment, review_payment, total |
| HandoverService | handover_create, handover_accept, handover_cancel |

Boundary/Control là lớp trách nhiệm trong thiết kế, không khẳng định có class Python mang tên đó. Phương thức cụ thể là hàm service. Các entity trong hình là class Python thật. Endpoint → service → repository/Session → DB; không gọi HTTP nội bộ. Class nguồn giữ riêng, mapping này ghi rõ khác biệt thay vì âm thầm đổi nguồn.

## Enum và toàn vẹn

- Bàn: EMPTY → IN_SERVICE → AWAITING_PAYMENT → CLEANING → EMPTY. Reject/cancel yêu cầu đưa về phục vụ; CONFIRMED chưa làm EMPTY.
- Phiên: ACTIVE → CLOSED hoặc MERGED; merged_into trỏ đích. Order gộp còn origin_session_id.
- Món: DRAFT → SENT → PREPARING → READY → SERVED; CANCELLED/UNAVAILABLE theo quy tắc. READY/PREPARING điều chỉnh chờ station, SERVED không xóa. Giao cả dòng.
- Tiền: PENDING → CONFIRMED / REJECTED / CANCELLED; mỗi phiên chỉ một yêu cầu đang hiệu lực dưới khóa transaction. Không có thanh toán chia nhỏ.
- Giao ca: PENDING → ACCEPTED / CANCELLED; snapshot phải khớp khi accept.
- Task: SUPPORT/MISSING/WRONG_ITEM/LATE/UNAVAILABLE; OPEN → RESOLVED.

Enum lưu chuỗi và được kiểm tại request/service, chưa có CHECK cho toàn bộ giá trị enum trong DB. FK/unique/check số lượng/sức chứa có DDL. Một hàng mutation_lock khóa mọi ghi và snapshot đọc; SQLite dùng BEGIN IMMEDIATE. Đây là lựa chọn thông lượng nhỏ có chủ đích, không giả có unique partial index MySQL.
