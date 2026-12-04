# Kiến trúc và cách đọc source

Một React SPA gọi một FastAPI backend, cùng MySQL. Không còn DemoOrder/DemoPayment hay PendingGroupAdapter. SQLite là đường chạy thử nhanh; MySQL 8.4 đã được dùng kiểm tra integration riêng.

- `backend/app/domain/models.py`: entity SQLAlchemy, FK/check/unique và bảng hỗ trợ. `rules.py`: kiểm version/trạng thái.
- `application/services/`: quyền, các ca sử dụng, giao dịch do caller quản lý. Hàm không tự commit.
- `infrastructure/repositories.py`: truy vấn dùng chung; `db.py`: begin/commit/rollback, hàng khóa; `security.py`: token hash/TTL/scrypt.
- `presentation/schemas.py`: request có kiểm tra; `main.py`: endpoint/serializer/snapshot/report.
- `frontend/src/services/api.ts`: một client, Bearer, idempotency header, lỗi mạng/401.
- `features/menu/cart.ts`: Zustand persist vào sessionStorage, key user:session; logout xóa nháp.
- `features/menu/Menu.tsx`: menu/phiếu nháp; `components/OperationDialog.tsx`: form thao tác; `components/Modal.tsx`: focus, busy, Escape.
- `App.tsx`: điều phối trang và snapshot; `styles.css`: màu/khoảng cách/responsive/in. App vẫn là thành phần điều phối khá dài; tách tiếp theo màn hình nếu sản phẩm tăng quy mô.

GET /workspace là hợp đồng snapshot chung cho UI. Hệ thống còn nhỏ nên một lần tải lấy các danh sách liên quan để tránh trộn dữ liệu giữa các response. Poll 8 giây, dừng khi dialog/busy; có sequence/generation để bỏ response cũ. Đây không phải WebSocket hoặc offline-first.

POST mutation bắt buộc Idempotency-Key, lưu kết quả cùng transaction. Cùng actor/key/path/body trả lại kết quả; payload khác trả 409. Mọi mutation lấy hàng khóa trước khi kiểm version, ghi nhiều bảng và lưu key. Lỗi ném ra rollback toàn bộ. Các test hai thread mở cùng bàn sử dụng các DB connection độc lập.

Phân quyền: menu UI hỗ trợ thao tác, server mới quyết định. User đổi vai trò không giữ snapshot của account trước. WAITER chỉ đổi phiên đang phụ trách và có ca. CASHIER chỉ đối soát; KITCHEN/BAR chỉ đổi món thuộc station.

Mô hình Class nguồn và code khác tên do chọn Python snake_case: Employee -> User, ShiftAssignment -> Shift; TableService/OrderService/PaymentService là các nhóm hàm trong application/services/. SessionHandover được hiện thực ở cấp phiếu ca có JSON snapshot nhiều phiên, khác một dòng mỗi phiên trong Class. ActiveOccupancy/Assignment/Idempotency/MutationLock/Token là bảng kỹ thuật bổ sung. ServiceIncident và yêu cầu SUPPORT dùng chung ServiceTask. Xem schema.sql và so-do/PTTKHT-FullProduct.drawio và bảng mapping để đối chiếu chi tiết.

## Tổ chức repo 1.1.0

Entity, service và router đã tách theo nghiệp vụ; xem module-map.md. `main.py` chỉ khởi tạo middleware/error/health và đăng ký router. Các màn hình được tách khỏi App.tsx; đường import public models/services được giữ tương thích. Không có thay đổi nghiệp vụ hoặc tách database theo thành viên.
