# Đọc và sửa sơ đồ

Mở `so-do/PTTKHT-FullProduct.drawio` trong diagrams.net: 16 tab đã chỉnh được bằng node/connector. Xem toàn bộ bằng So-do-trien-khai.pdf hoặc index.html. Mã NV/UC để ở bảng truy vết, không in lên BFD/UC.

Sequence dùng :ClassName, actor hình người và ký hiệu Boundary/Control/Entity. Các instance cùng class phân biệt bằng dòng chú thích dưới tên. Header/ký hiệu/lifeline được nhóm để không lệch khi kéo. TableService/OrderService… là lớp trách nhiệm thiết kế, mapping hàm thật trong schema-mapping.md.

Activity hiện cập nhật quy trình gọi món theo ba swimlane liên tục. Các Activity khác của nguồn được giữ riêng; chưa tuyên bố đã vẽ lại toàn bộ bộ báo cáo. Không thêm bảy loại chỉ để đủ số.

Muốn tái sinh bằng script: cài backend dependencies + reportlab và pypdf, font Arial có sẵn Windows; chạy lần lượt `diagram-tools/build_product_diagrams.py`, `diagram-tools/extend_diagrams.py`, `diagram-tools/add_table_sequences.py` từ bất kỳ cwd. schema.plain/schema-relations.json là snapshot layout/quan hệ đã xuất kèm; khi schema đổi, cập nhật chúng trước. Chạy script có thể ghi đè chỉnh tay, nên lưu bản sao Draw.io trước. App chạy không cần các thư viện vẽ này.
