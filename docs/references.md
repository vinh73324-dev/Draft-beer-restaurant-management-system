# Tham khảo đã đọc

Ngày đọc 04/12/2026. Tài liệu web được coi là tham khảo, không thay yêu cầu nhóm.

- https://www.odoo.com/documentation/saas-19.2/applications/sales/point_of_sale/restaurant.html : cách đặt bàn, tách nhìn bàn/order và chuyển/gộp. Áp dụng trong điều hướng bàn và phiếu; không lấy booking/chia bill/tip.
- https://resto-support.lightspeedhq.com/hc/en-us/articles/226306247-Placing-basic-orders : gửi món theo bar/kitchen và phân biệt đã gửi. Áp dụng station và nút gửi từng lượt; không tích hợp máy in bếp.
- https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions : input có nhãn/hướng dẫn. Áp dụng label, mô tả và required; chưa chứng nhận WCAG đầy đủ.
- https://docs.sqlalchemy.org/en/20/orm/session_transaction.html : Session transaction và rollback. Áp dụng transaction một backend; không hai-phase commit.
- https://fastapi.tiangolo.com/tutorial/security/ : Bearer/OpenAPI. Dùng token opaque có TTL phía server; không sao chép một ví dụ JWT không cần thiết.
- https://dev.mysql.com/downloads/mysql/8.4.html : MySQL 8.4.13 ZIP, checksum MD5 7b94489d5524dea9b27097068bea25a8 đã khớp khi tải. Chạy trên loopback cổng riêng, database riêng; binary/credential không đi vào ZIP sản phẩm.
- OOP cục bộ `D:/Codex/2026-11-18/hang/work/Web-quan-ly-ban-hang`: BanHangService/controller/repository/DTO, giao dịch và lỗi theo trường. Không mang kho theo lô/khuyến mại/điểm vào POS.

Dependencies frontend dùng các bản cụ thể kế thừa source đang chạy và Zustand 5.0.8; không nâng lên mọi phiên bản mới chỉ vì có thông báo. Xem package.json/pnpm-lock.yaml.

- [React: giữ và reset state](https://react.dev/learn/preserving-and-resetting-state): định danh component/state theo ngữ cảnh. Áp dụng reset khi đổi account, nháp định danh user:session; không coi đổi nhãn giao diện là reset dữ liệu.
- [Zustand persist](https://zustand.docs.pmnd.rs/integrations/persisting-store-data): createJSONStorage với sessionStorage. Áp dụng giỏ nháp trong cùng tab; logout xóa nháp, không lưu token chung vào store.
- [Radix Dialog](https://www.radix-ui.com/primitives/docs/components/dialog): Title/Description, giữ focus, Escape và trả focus. Áp dụng Modal; kiểm thêm khi busy để không đóng nhầm.
- [Vite guide](https://vite.dev/guide/): yêu cầu Node tương thích và quy trình build. Bản build được thử với runtime có sẵn; hướng dẫn dùng Node 22.12+ hoặc 24. Người xem dist không cần Node.
- [Lightspeed Table Service](https://k-series-support.lightspeedhq.com/hc/en-us/articles/360051089273-Adding-orders-in-Table-Service-mode): gán bàn/số khách, lưu/gửi món và lượt thêm chỉ gửi phần mới. Áp dụng order theo lượt và station; không lấy seat/course/chia bill/tip.
