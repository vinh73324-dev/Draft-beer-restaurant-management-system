# Cách tra cứu toàn nhóm

1. `phan-cong-nguon.csv`: 49 CV + 26 W từ workbook; giữ tọa độ worksheet/dòng và các cột trống. Trạng thái Xong được đọc ở cột trạng thái của nguồn, không nhầm với cột “Khi chưa xong”.
2. `delivery-trace.csv`: nối từng CV/W với UC/NV và đầu ra cục bộ; phân công gốc được giữ nguyên. Các việc viết chương, review/nộp chung không tự được đánh dấu hoàn thành vì code chạy.
3. `implementation-trace.csv`: đủ UC01–UC24 → NV → quy tắc → Class/ERD/Sequence/Activity → endpoint/service → entity → màn hình → kiểm tra.
4. `traceability.csv`: bản gọn theo ranh giới module Tuyến/Vinh/QAnh. Các đường `GET workspace → ...` là trường trong cùng snapshot, không phải endpoint GET riêng.

Use Case tổng quát gộp các mục tiêu thành 12 ellipse chính + tương tác bếp/thu ngân trong một hình. Chi tiết 24 UC vẫn nằm ở bảng, không đổi mã nguồn. Báo cáo ca mở rộng không tự tạo UC25.
Sơ đồ cập nhật 16 trang: kiến trúc, BFD, catalog bảng 5 trang, sequence gọi món/thu ngân/bàn giao/mở/chuyển/gộp, quan hệ schema, Activity gọi món, Use Case tổng quát. Chỉ các sơ đồ liên quan thay đổi được cập nhật; nguồn Draw.io còn lại được giữ trong sources/. Không tuyên bố đã viết lại toàn bộ báo cáo hoặc kiểm tra layout mọi trang nguồn.
