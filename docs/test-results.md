# Kết quả kiểm tra — 04/12/2026

| Hạng mục | Kết quả thực | Bằng chứng |
|---|---|---|
| Backend MySQL, chạy toàn bộ suite bằng venv cài mới từ lock | **34 passed**, 153,84 giây | mysql-final-tests.xml; test-cases.csv |
| Backend SQLite | **27 core + 7 bổ sung passed**, hai lượt riêng (91,82 + 24,28 giây) | sqlite-tests.xml; sqlite-extra-tests.xml |
| Frontend contract / Zustand | **8 passed**, lượt cuối 1,01 giây | frontend/tests/contracts.test.cjs; frontend-tests.xml từ lượt trước cũng 8 passed |
| TypeScript / Vite production | PASS; 1.643 modules; JS 276,98 kB (gzip 87,23), CSS 27,20 kB | frontend/dist; không có lỗi TS |
| Migration MySQL DB mới | PASS trên pttkht_full và pttkht_e2e, baseline 001 | health database=mysql; e2e-http-result.json; schema.sql |
| HTTP E2E xuyên server/MySQL | PASS, đủ bước nghiệp vụ, tổng sau chuyển/gộp 104.000 đồng | e2e/api_workflow.py; e2e-http-result.json |
| Cài/chạy thư mục mới có dấu cách | PASS: tạo venv, cài 31 gói lock, migrate/seed SQLite, health + frontend, dừng đúng process | startup-check.json |
| Script PowerShell | NOT RUN do ExecutionPolicy máy chặn; không đổi chính sách | dùng run_demo.py và START-DEMO.cmd thay thế |
| Chạy từ ZIP đã giải nén | PASS health/frontend và login qua proxy; 18 bàn, 16 món, 0 phiên ban đầu | startup-extracted-zip.json; startup-login-proof.json; dependencies tái sử dụng từ venv cài sạch, DB mới |

Có 1 DeprecationWarning từ Starlette TestClient/AnyIO; không phải lỗi nghiệp vụ. Những lượt ban đầu phát hiện thiếu Decimal, MySQL DATETIME làm tròn và proxy thiếu Idempotency-Key; đã sửa rồi chạy lại phạm vi liên quan. Không dùng con số kiểm thử V6 làm kết quả bản này.

## Kiểm tra trực tiếp bằng trình duyệt

Môi trường: in-app Chromium, FastAPI 8010, MySQL riêng 3308, giao diện 5178; proxy thử lỗi 5181. Dữ liệu minh họa, không có thanh toán ngân hàng thật.

| Trường hợp | Expected | Actual |
|---|---|---|
| Tuyến mở B01 4 khách, tạo bia + lạc ghi chú, lưu/gửi | Lượt DRAFT rồi SENT; tổng 40.000 | PASS |
| Bếp/quầy đăng nhập riêng | Bếp chỉ lạc; quầy chỉ bia; PREPARING → READY | PASS |
| Waiter phục vụ, gửi yêu cầu; cashier xác nhận; waiter kết thúc/dọn | Không dùng quyền waiter để nhận tiền; CLEANING rồi EMPTY | PASS; ảnh thu-ngan.jpg |
| Tải lại trang sau mutation | Trạng thái DB vẫn còn | PASS, gồm sau mở B03 |
| Hai tab cùng giữ form B02 cũ | Chỉ một mở thành công; tab kia xung đột | PASS; conflict-two-tabs.jpg |
| Proxy mất kết nối | Giữ snapshot cũ, khóa mutation; không báo đã lưu | PASS; network-error.jpg |
| Khôi phục mạng, tải lại | Hết cảnh báo stale; mở lại thao tác | PASS |
| Nhấn đúp Mở bàn khi proxy trì hoãn 3 giây | Nút bận; chỉ một POST | PASS; B03 đúng một request trong log kiểm tra, một phiên sau reload |
| 390×844 / 768×1024 / 1440×900 | Không tràn ngang | PASS; screenshot ba kích thước; scrollWidth 390/768/1425 ≤ viewport |
| Escape đóng form / trả focus | Dialog đóng, focus B02 | PASS |
| Đổi tài khoản | Snapshot và nháp không lẫn | PASS trên UI nhiều vai trò, 3 store assertions |

HTTP E2E chạy đầy đủ món hết/hủy/gọi thêm/chuyển/gộp/chăm sóc/bàn giao 2 bước/reject-retry-confirm/đóng-dọn. Luồng browser chạy lõi nhiều vai trò, không tuyên bố đã click toàn bộ E2E mở rộng trong browser. Chưa kiểm Safari/iOS, máy in vật lý, WCAG toàn diện hoặc thử tải lớn.

Thực đơn/phiếu nháp cũng đã thử ở 1440 và 390 px: chọn 2 món tính 40.000 đồng, mobile Xem phiếu/Về thực đơn giữ nội dung; giảm về 0 xóa đúng từng dòng. Ảnh menu-desktop.jpg và mobile-cart.jpg. Nháp kiểm tra đã được bỏ trước khi kết thúc.

## Kiểm tra sơ đồ và gói

PDF vector 16 trang đã render và kiểm tra trực quan: bố cục, chữ tiếng Việt, đầu lifeline, nhãn căn tâm, actor hình người, không stereotype thừa; Activity ba làn đen trắng, Use Case tổng quát một hình. ERD là overview FK + catalog chi tiết, không phải bản vẽ khảo sát mới. Draw.io là nguồn chỉnh được; file gốc nhóm lưu sources/.
Kết quả CRC, giải nén và kiểm manifest ở verification.json sau đóng gói. Gói không mang DB/phiên đăng nhập/dependencies cài sẵn/secret.
