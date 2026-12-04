# Kiểm tra bản repo sau khi tách module — 04/12/2026

| Hạng mục | Kết quả | Bằng chứng |
|---|---|---|
| Backend SQLite, toàn suite | 34 passed; 83,48 giây | module-sqlite-tests.xml |
| Backend MySQL 8.4.13, toàn suite | 34 passed; 115,20 giây | module-mysql-tests.xml |
| Frontend contract/store | 8 passed | tests/contracts.test.cjs; module-frontend-tests.xml |
| TypeScript + Vite | PASS | build sau tách 8 màn hình; artifacts tạo ở frontend/dist, không đưa vào Git |
| HTTP E2E bản module | PASS | e2e-http-result.json; mở/gọi/chuyển/gộp/chăm sóc/giao ca/reject-confirm/đóng-dọn; tổng 104.000 VND |
| Hợp đồng và CSDL | Giữ route/body và schema; chỉ version/tag OpenAPI được cập nhật | openapi.json; schema.sql; mapping module-map.md |

Refactor đã phát hiện các endpoint read model từng dùng helper ngầm `svc.rows/get/ensure` từ file tổng; đã đổi sang import repository/rule rõ ràng, rồi chạy lại cả hai suite đạt. Không dùng kết quả trước sửa làm PASS. Có 1 warning Starlette TestClient/AnyIO deprecated, không phải lỗi nghiệp vụ.

File này ghi kết quả bản repo 1.1.0; test-results.md ghi các quan sát giao diện trước khi tách module. Các báo cáo tự động cũ và bằng chứng đóng ZIP đã được loại khỏi repo để tránh nhầm với phiên bản hiện tại. E2E mới chạy trên DB demo SQLite riêng; tính toàn vẹn MySQL được kiểm qua 34 ca integration trên DB test riêng. Các giới hạn ngân hàng/máy in/WCAG/Safari vẫn giữ trong known-limitations.md.
