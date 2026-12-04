# Quy ước commit và làm việc nhóm

Commit tách theo thay đổi thực tế, dùng tiếng Việt có dấu, nêu rõ nghiệp vụ. Mẫu: `feat(ban): Quản lý mở, chuyển, gộp và dọn bàn phục vụ`. `feat` cho chức năng, `test` cho kiểm thử, `docs` cho tài liệu, `chore` cho cấu hình. Không ghi “update code”, “fix”, “hoàn thành” chung chung.

Bản đưa lên repo được chia theo thứ tự: cấu hình → CSDL/hạ tầng → tài khoản → ca/bàn → thực đơn/order → phục vụ/sự cố → thu ngân → bàn giao → báo cáo/lịch sử → tích hợp UI/API → kiểm thử → tài liệu/sơ đồ. Các module được ráp và kiểm tra đầy đủ ở commit tích hợp trở đi; commit giữa chuỗi là từng phần triển khai, không cam kết có thể chạy độc lập mọi thời điểm.

Ranh giới Tuyến/Vinh/QAnh ở module-map.md; không đổi author hoặc lùi ngày commit để giả lịch sử của ba thành viên. Commit trong lượt tổ chức repo dùng danh tính Git hiện tại Tuyen0202 và email đã cấu hình trên máy. Mỗi người tiếp tục commit phần tự sửa bằng tài khoản của mình.

Sau lần đầu: tạo nhánh `feat/ten-nghiep-vu` hoặc `fix/ten-loi`, commit gọn theo mục đích, push rồi tạo PR để nhóm review. Không force push main, không đưa DB/.env/node_modules/dist/secret vào Git. Xem diff trước khi commit, test đúng phần ảnh hưởng rồi push. Không đánh dấu trạng thái Drive tự động từ commit.
