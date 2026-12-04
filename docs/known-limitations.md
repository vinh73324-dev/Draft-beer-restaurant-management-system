# Giới hạn thực tế

- Đây là ứng dụng đồ án local, chưa triển khai công khai, chưa audit bảo mật production/rate limit/khôi phục tài khoản. Token lưu sessionStorage, máy dùng chung cần logout; không dùng tài khoản thật trong demo.
- Đã kiểm thử MySQL riêng, không khẳng định đã merge vào repository hoặc database thật của nhóm. Không thay đổi source của Vinh/QAnh ở nơi khác.
- Giao cả dòng món; không chia phần đã giao, chia bill, thanh toán nhiều lần, trả hàng sau đã thu, hoặc tách bàn nâng cao. Confirm sai phải xử lý thủ tục ngoài phần MVP, không có nút waiter tự sửa tiền.
- Menu quản trị bằng seed/script vận hành, không có dashboard admin. KITCHEN/BAR là màn hình tối giản theo sơ đồ mới.
- Report là cohort phiên mở trong khoảng UTC và trạng thái bàn hiện tại; không gọi là doanh thu theo ngày thu hay báo cáo kế toán. Số tiền xác nhận cohort chỉ có trong API.
- Khóa toàn cục và snapshot tải nhiều dữ liệu phù hợp 18 bàn mẫu, chưa benchmark tải lớn; lịch sử UI 100 bản gần nhất, query hiện chưa tối ưu pagination.
- Các trường lỗi từ API có metadata fields, UI hiện hiển thị thông báo lỗi form chung và native validation cho trường; chưa ánh xạ mọi lỗi server ngay dưới từng input.
- Đã kiểm tra thao tác trình duyệt theo minh chứng; chưa audit WCAG toàn bộ hoặc trình duyệt Safari/iOS. Print dùng trình duyệt, chưa gắn máy in vật lý hay ngân hàng.
- Chưa khảo sát tại nhà hàng có biên bản; menu/nhân viên/sức chứa đều giả định.
- Bộ Draw.io nguồn được giữ riêng. Các hình cập nhật minh họa implementation; chưa thay tài liệu Drive và cần nhóm duyệt các khác biệt đã liệt kê.
