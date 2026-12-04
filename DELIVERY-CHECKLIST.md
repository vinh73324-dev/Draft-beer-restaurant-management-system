# Đối chiếu bản bàn giao

| Yêu cầu | Mức đạt | File/bằng chứng |
|---|---|---|
| Đọc Docs, Checklist, 7 Draw.io mới | Đã đọc nội dung; layout nguồn chỉ trích nhãn, chưa kiểm mọi trang cũ | docs/source-audit.md; docs/sources/ |
| Cả ba module, cùng backend/DB | Đạt bản local | backend/app; frontend/src; docs/architecture.md |
| UC01–24, NV01–17 và CV/W gốc | Có mapping đủ 24 UC, 49 CV, 26 W; không đổi trạng thái nhóm | docs/implementation-trace.csv; delivery-trace.csv |
| Auth/ca/quyền; bàn/mở/chuyển/gộp/dọn | Đạt | 34 test MySQL; Sequence-ban.drawio |
| Thực đơn/order/giá snapshot/gọi thêm/đổi-hủy | Đạt | Menu.tsx; services.py; test-cases.csv |
| Món/sự cố/chăm sóc | Đạt chính sách giao cả dòng | role-matrix.md; decisions.md |
| Tạm tính/thu ngân/reject/confirm/khóa bill | Đạt xác nhận thủ công, không ngân hàng | HTTP E2E; thu-ngan.jpg |
| Bàn giao hai bước/snapshot/all-or-nothing | Đạt | tests/test_edges.py; sequence-handover |
| Báo cáo ca/lịch sử/CSV | Đạt thống kê vận hành; chưa báo cáo kế toán | docs/decisions.md; bao-cao.jpg |
| MySQL migration/constraint/race/rollback | Đạt DB riêng và venv mới | mysql-final-tests.xml; schema.sql |
| UI nhiều vai trò, mạng/2 tab/nhấn đúp/responsive/Escape | Đã thử; chưa audit toàn bộ thiết bị/WCAG | docs/test-results.md; screenshots/ |
| Lỗi server tại từng input | Một phần: lỗi chung trong form + native validation, chưa map mọi field server | docs/known-limitations.md |
| Bộ chạy Windows | Python/CMD đã thử thư mục mới; PS bị ExecutionPolicy chặn, giữ lựa chọn cho máy cho phép | run_demo.py; START-DEMO.cmd; startup-check.json |
| API/schema/UML cơ bản chỉnh được | Đã cập nhật hình bị ảnh hưởng; không xuất lại toàn bộ sơ đồ nguồn | docs/openapi.json; schema.sql; schema-mapping.md; so-do/ |
| Hướng dẫn demo/bảo vệ/nguồn tham khảo | Có | README.md; docs/demo-guide.md; references.md |
| ZIP sạch và giải nén | Xem kết quả thực sau đóng gói | docs/verification.json; MANIFEST.sha256 |
| Viết lại/nộp báo cáo nhóm, sửa Drive/OOP | Chưa làm và không tự tác động | Không thuộc thao tác code local; nhóm review quyết định trước khi nhập báo cáo |

Đây là bản sản phẩm đồ án local có kiểm tra, không phải cam kết production hoặc tuyên bố hoàn thành mọi checkbox Drive.

## Bản repo module 1.1.0

Code đã tách domain/service/router và 8 màn hình frontend. Xem docs/module-map.md và docs/module-validation.md. Repo loại dist/dependencies/DB/.env/cache và bản tải Drive gốc; build frontend trước khi chạy run_demo.py. Các dòng ZIP ở bảng trên là bản bàn giao 1.0, không phải mô tả một file ZIP nằm trong repo.
