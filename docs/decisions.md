# Quy tắc triển khai đã chọn

| Vấn đề | Các nguồn | Phương án trong code | Lý do / kiểm tra |
|---|---|---|---|
| Vai trò bếp/quầy | MVP cũ không có dashboard; Class/Use Case 03/12 có KITCHEN/BAR | Màn hình tối thiểu chỉ cập nhật món đúng station, tài khoản riêng | Chạy được luồng chuẩn bị thật, không cho WAITER tự đóng vai bếp; test_station_and_waiter_permissions. |
| BFD | Docs cũ 6 nhóm, góp ý 8 nhóm; BFD 03/12 có 8 | Giữ 8 nhóm của bản mới; tên cấp 1 đổi sang động từ | Không cộng thêm nhánh sự cố trùng; xem sơ đồ cập nhật. |
| Tiền | QR trong phân công cũ; đặc tả yêu cầu cashier | Xác nhận thủ công sau đối chiếu, CASH/TRANSFER chỉ ghi phương thức; không có QR ngân hàng | Không suy trạng thái tiền từ ảnh QR. Màn hình thu ngân tối giản được yêu cầu trong prompt này. |
| Phiên / bàn | Class/SQL mới có merged_into và lịch sử link | ACTIVE/CLOSED/MERGED; IN_SERVICE/AWAITING_PAYMENT/EMPTY/CLEANING | Gộp nguồn còn dấu vết; liên kết cũ released_at, bảng active_occupancy giữ unique table. |
| Gộp | Hai phiên khác nhau và chưa khóa tiền | Cùng người phụ trách; dồn order/task về đích, giữ origin_session_id và các bàn | Không tự lấy phiên của nhân viên khác; bàn giao trước nếu cần đổi trách nhiệm. |
| Chuyển | Giữ phiên, không tạo lại order | Chuyển cả nhóm sang một bàn trống đủ chỗ, nguồn CLEANING | Chọn chính sách tối thiểu rõ; tách bàn nâng cao ngoài phạm vi. |
| Ca/khu vực | Nguồn có phân công | WAITER cần ca đang hoạt động khi đổi phiên; quyền theo Assignment | Một ca nhận chính, danh sách khu vực được phép độc lập. Seed phân cả 3 khu vực cho 3 waiter để demo; dữ liệu thật cấu hình Assignment. |
| Phục vụ số lượng | Nguồn nói giao đủ | Giao cả dòng một lần; thiếu/sai ghi sự cố | Không giả hỗ trợ giao từng lượng khi schema không lưu số đã giao. |
| Đổi/hủy | Món đã làm cần chấp thuận | DRAFT/SENT sửa hoặc hủy; PREPARING/READY chờ station duyệt; SERVED không sửa | Pending_qty=0 nghĩa hủy; Qty gốc luôn >0. ItemChange ghi lịch sử. |
| Món hết | UC10 và menu.available | Station báo UNAVAILABLE tạo sự cố và ngừng chọn món toàn thực đơn | Mở lại bằng script vận hành, không thêm quyền admin cho waiter. |
| Bill và món | Có cảnh báo món chưa xong ở đặc tả | Không yêu cầu tiền khi còn dòng chưa SERVED/CANCELLED, điều chỉnh hoặc task OPEN | Chọn điều kiện chặt để tránh thu rồi quên món. Phiên trống không có tiền chưa đóng bằng luồng cashier. |
| Thay đổi bill | V6 băm fixture; sản phẩm thật cần revision | bill_revision tăng khi đổi tiền; PENDING/CONFIRMED khóa mutation bill; cashier kiểm revision + total | Không dùng xác nhận cũ. Hủy PENDING có lý do để gọi thêm; confirmed không tự mở lại. |
| Bàn giao | UC23 có xác nhận người nhận, V6 một bước | PENDING -> ACCEPTED/CANCELLED, nhận toàn bộ một lần | Snapshot gồm nội dung/phiên bản, thay đổi thì hủy và gửi bản mới; tạo ca nhận nếu chưa có. |
| Thời gian | SQL nguồn DATETIME | UTC chính xác tới giây, API suffix Z, UI hiển thị địa phương | Tránh MySQL DATETIME(0) làm tròn vào tương lai; test báo cáo đã phát hiện và kiểm lại. |
| Khóa | Đồ án ít bàn | Một hàng mutation_lock FOR UPDATE cho mọi mutation và snapshot đọc | Dễ giải thích và bảo vệ tính nhất quán; thông lượng giới hạn, chưa phù hợp chuỗi lớn. Không cần deadlock retry nhiều khóa trong thiết kế một khóa này. |
| Báo cáo | BFD mới ghi báo cáo ca, Docs cũ nói doanh thu ngoài MVP | Phiên/khách/task/trạng thái bàn, xuất CSV; tiền cohort chỉ API giải thích rõ | Không dashboard doanh thu kế toán, không số ngẫu nhiên, không cộng các đơn vị bia khác nhau. |

Đây là lựa chọn triển khai cục bộ theo yêu cầu mở rộng của người dùng; chưa đổi tài liệu chung hay ghi nhóm đã nghiệm thu.
