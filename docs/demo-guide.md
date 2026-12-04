# Trình diễn 8–10 phút

1. (1 phút) Giải thích phạm vi ba module, một backend/database, dữ liệu seed minh họa. Login `tuyen`, nhận Sân vườn.
2. (1 phút) Mở B01 với 4 khách và lưu ý. Nói rõ bàn vật lý khác phiên khách.
3. (2 phút) Chọn bia + món ăn, ghi chú, lưu nháp rồi gửi. Login `quay`/`bep` riêng để thấy đúng món; PREPARING -> READY. Trở lại phục vụ xác nhận giao đủ. Gọi thêm tạo lượt thứ hai; giá cũ giữ snapshot.
4. (1 phút) Thử đổi món đang làm: waiter gửi đề nghị, station duyệt. Báo hết tạo sự cố và ngừng chọn món; waiter hủy/thay rồi đóng sự cố có kết quả.
5. (1 phút) Chuyển B01 -> B03; giữ phiếu. Gộp hai phiên còn phục vụ; giữ origin_session_id và lịch sử link. Nêu điều kiện không gộp khi chờ tiền.
6. (1 phút) Bàn giao từ Tuyến sang Vinh, preview công việc, đăng nhập Vinh xác nhận; chưa nhận thì vẫn Tuyến chịu trách nhiệm.
7. (1 phút) Vinh gửi tạm tính. Login `thungan`, từ chối có lý do, gửi lại rồi xác nhận đúng số tiền. Nhấn mạnh waiter không có quyền confirm.
8. (1 phút) Vinh xác nhận khách rời -> CLEANING -> xác nhận dọn -> EMPTY. Tải lại, lịch sử và báo cáo ca/CSV.

Hỏi đáp:
- Chuyển không tạo lại order vì order theo session, không theo vị trí bàn.
- Gộp khác chuyển: hợp nhất hai session, giữ hai nhóm phiếu và task; nguồn MERGED để tra.
- Snapshot giá giữ lịch sử khi giá menu đổi. Decimal tránh sai số tiền float.
- Idempotency bảo vệ retry, version bảo vệ quyết định trên snapshot cũ; hai việc khác nhau.
- Transaction bảo vệ nhiều bảng; lỗi giữa chừng rollback; một hàng lock là lựa chọn MVP dễ kiểm chứng.
- QR không chứng minh đã thu. Người/giờ/bill_revision của xác nhận mới quyết định được đóng.
- Thanh toán xong chưa EMPTY vì khách và công việc dọn bàn còn thực tế cần xác nhận.
- UTC lưu thống nhất, MySQL DATETIME(0) ghi tới giây; UI đổi sang giờ địa phương.
- Muốn mở rộng: đọc decisions/schema, thêm UC/quy tắc/test rồi service/API/UI; không thêm bảng/enum chỉ ở một phía.

Kịch bản tự động HTTP: e2e/api_workflow.py trên database demo mới riêng, dùng B13/B14/B15. Nó kiểm tổng 104000 VND, món hết, gọi thêm, chuyển/gộp, hai bước giao ca, 403 waiter, reject/retry/confirm, đóng/dọn và báo cáo.
