# Đối chiếu nguồn - 04/12/2026

| Nguồn | Đã đọc | Sử dụng và giới hạn |
|---|---|---|
| Docs PTTKHT | Bản export TXT đầy đủ 58.523 ký tự | Phân công ba người, cây thư mục, nghiệp vụ, công nghệ và 24 UC; lưu sources/PTTKHT-latest.txt. |
| Checklist | XLSX toàn workbook và bốn worksheet XML | sources/Checklist-latest.xlsx; sheet1–4-all.csv. Gviz tab backend chỉ trả 8 việc đầu nên không dùng riêng để kết luận phân công. Các ô rỗng cũng được giữ. |
| 7 file Draw.io sửa 03/12 | Tải XML và trích nhãn mọi tab | BFD, Class, ERD, MySQL, Sequence, Activity, Use Case. Nhãn ở *.labels.txt; chưa kiểm tra trực quan từng trang của toàn bộ nguồn cũ. Không coi nhãn là kiểm tra layout. |
| Class Diagram.drawio.pdf 26/11 | Bản lịch sử đã đọc trong quá trình V6 | Bản Class 03/12 được ưu tiên cho triển khai này. |
| Tuyến V6 | models/services/security/db/API, frontend và hướng dẫn | Dùng lại ý tưởng token băm, scrypt, version và transaction; phần domain/order/payment viết cho sản phẩm chung, không dùng fixture làm module thật. |
| OOP quản lý kho/bán hàng | README, service, CSS và mục UI báo cáo | Học transaction, DTO, lỗi nhập và phân quyền. Không chuyển tồn kho theo lô/điểm khách vào nhà hàng. Không sửa OOP. |
| Thư mục tham khảo | Danh mục đã được kiểm tra ở lượt soạn prompt | Không sao chép nghiệp vụ/số liệu khảo sát. Lần triển khai không khẳng định đã đọc toàn bộ PDF trong đó. |

Drive không được sửa. Trạng thái nguồn là tình trạng Checklist, không phải trạng thái nghiệm thu code cục bộ. Bản nguồn có điểm khác nhau giữa phần mô tả MVP và các sơ đồ 03/12; xem decisions.md.

Bản repo Git 1.1.0 không lưu các bản tải gốc trong sources/; xem sources/README.md để mở Drive hoặc dùng ZIP bàn giao 1.0. Bảng nguồn bên trên ghi việc đã đọc, không ngụ ý mọi bản gốc được đưa lên Git.
