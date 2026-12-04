# Ghi nhận kiểm tra giao diện và sơ đồ — 04/12/2026

Các quan sát dưới đây được ghi trước khi tách module. Kết quả kiểm thử tự động mới nhất nằm tại [module-validation.md](module-validation.md); mã kiểm thử vẫn được giữ để chạy lại.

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

PDF vector 16 trang đã render và kiểm tra trực quan: bố cục, chữ tiếng Việt, đầu lifeline, nhãn căn tâm, actor hình người, không stereotype thừa; Activity ba làn đen trắng, Use Case tổng quát một hình. ERD là overview FK + catalog chi tiết, không phải bản vẽ khảo sát mới. Draw.io là nguồn chỉnh được; xem docs/sources/README.md về tài liệu gốc của nhóm.
Repo không chứa DB, phiên đăng nhập, dependencies cài sẵn hoặc secret. Các bằng chứng đóng ZIP cũ đã được loại khỏi repo.
