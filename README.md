# Hệ thống quản lý nhà hàng bia hơi

Ứng dụng quản lý bàn, gọi món, phục vụ, thanh toán và bàn giao ca. Backend dùng FastAPI, SQLAlchemy và Alembic; frontend dùng React, TypeScript và Vite. Hỗ trợ MySQL và SQLite.

## Chức năng

- Đăng nhập và phân quyền nhân viên phục vụ, thu ngân, bếp và quầy.
- Nhận ca, mở bàn, chuyển bàn, gộp bàn, kết thúc và dọn bàn.
- Tìm món, lưu phiếu nháp, gửi món, gọi thêm, đổi và hủy món.
- Theo dõi tiến độ phục vụ, xử lý sự cố và yêu cầu chăm sóc.
- Tạm tính, đối soát thanh toán và bàn giao ca hai bước.
- Xem báo cáo ca, xuất CSV và tra cứu lịch sử thao tác.

Sơ đồ bàn hiển thị thời gian phục vụ và công việc cần xử lý. Thu ngân có bộ lọc hàng chờ; lịch sử hỗ trợ tìm kiếm theo người và nội dung. Báo cáo nhận thời gian địa phương từ trình duyệt và chuyển sang UTC để truy vấn; API mặc định lấy từ đầu ngày Việt Nam. Trạng thái bàn trong báo cáo là hiện tại, còn tiền xác nhận tính theo các phiên mở trong khoảng đã chọn.

Bếp/quầy cập nhật “Bắt đầu làm” và “Món đã sẵn sàng” ngay trên dòng món. Với bàn chờ dọn, bấm “Xác nhận đã dọn xong” khi bàn đã thực sự sẵn sàng. Các thao tác hủy món, gộp bàn, bàn giao và thu tiền vẫn có bước kiểm tra. Bộ lọc bàn và món được giữ riêng khi chuyển màn hình. Nếu máy chủ không phản hồi trong 20 giây, ứng dụng báo lỗi và không tự gửi lại thao tác; hãy kiểm tra trạng thái trước khi thử lại.

## Yêu cầu

- Python 3.12 trở lên.
- Node.js 24 và pnpm 11.25.0.
- MySQL 8.4 nếu dùng MySQL; chạy nhanh bằng SQLite không cần máy chủ database.

## Cài đặt và chạy

```powershell
git clone https://github.com/vinh73324-dev/Draft-beer-restaurant-management-system.git
cd Draft-beer-restaurant-management-system
cd frontend
npx --yes pnpm@11.25.0 install --frozen-lockfile
npx --yes pnpm@11.25.0 build
cd ..
python scripts/run_demo.py
```

Lần đầu cần Internet để cài thư viện. Bộ chạy tạo virtualenv, cài dependencies, migrate và tạo dữ liệu mẫu. Nhập mật khẩu ít nhất 10 ký tự khi được hỏi.

Mở **http://127.0.0.1:5173**. Giữ terminal mở; nhấn **Ctrl+C** để dừng.

| Tài khoản mẫu | Vai trò |
|---|---|
| `tuyen`, `vinh`, `qanh` | Nhân viên phục vụ |
| `thungan` | Thu ngân |
| `bep` | Bếp |
| `quay` | Quầy |

Mật khẩu là giá trị đã nhập khi tạo dữ liệu mẫu. Chạy lại seed không thay mật khẩu tài khoản đã tồn tại.

Nếu cổng đang được dùng:

```powershell
python scripts/run_demo.py --api-port 8010 --web-port 5178
```

## Cấu hình MySQL

Tạo database mới với charset `utf8mb4` và tài khoản có quyền trên database đó. Sao chép `backend/.env.example` thành `backend/.env` rồi điền cấu hình, hoặc đặt biến môi trường:

```powershell
$env:DATABASE_URL='mysql+pymysql://USER:PASSWORD@127.0.0.1:3306/restaurant?charset=utf8mb4'
python scripts/run_demo.py
```

URL-encode các ký tự đặc biệt trong mật khẩu. Migration ban đầu dành cho database mới. Không commit `.env` hoặc dữ liệu database.

## Phát triển

Trong `backend/`, tạo và kích hoạt virtualenv, đặt `DATABASE_URL` và `DEMO_PASSWORD` trong môi trường hoặc `.env`, rồi chạy:

```powershell
python -m pip install -r requirements.lock.txt
python -m alembic upgrade head
python scripts/seed.py
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Mật khẩu mẫu cần ít nhất 10 ký tự. Chạy frontend từ thư mục `frontend/`:

```powershell
npx --yes pnpm@11.25.0 dev
```

Vite chuyển tiếp API đến backend ở cổng 8000. Tài liệu API tự sinh tại **http://127.0.0.1:8000/docs**.

## Kiểm thử

Trong `backend/`, với virtualenv đã kích hoạt:

```powershell
python -m pytest -q
```

Mặc định dùng SQLite tạm. Để kiểm thử MySQL, đặt `MYSQL_TEST_URL` đến database riêng có tên bắt đầu bằng `pttkht_test`. Fixture sẽ xóa và tạo lại bảng trong database kiểm thử này.

Trong `frontend/`:

```powershell
npx --yes pnpm@11.25.0 test
npx --yes pnpm@11.25.0 build
```

Kiểm thử xuyên API: khởi động backend trên database mẫu riêng với B13, B14, B15 trống; đặt `DEMO_PASSWORD` và `E2E_BASE_URL`, rồi chạy từ thư mục gốc:

```powershell
python e2e/api_workflow.py
```

Kết quả ghi vào `.local/e2e-http-result.json`. Kịch bản thay đổi dữ liệu nên chỉ chạy trên database kiểm thử.

## Cấu trúc

```text
backend/
  app/domain/                   # Mô hình dữ liệu và quy tắc
  app/application/services/     # Xử lý nghiệp vụ theo module
  app/infrastructure/           # Database, repository và xác thực
  app/presentation/             # API và schema request
  alembic/                      # Migration
  scripts/                      # Dữ liệu mẫu và công cụ quản lý
  tests/                        # Kiểm thử backend
frontend/
  src/features/                 # Màn hình theo chức năng
  src/components/               # Thành phần giao diện dùng chung
  src/services/                 # HTTP client
  tests/                        # Kiểm thử frontend
e2e/                            # Kiểm thử xuyên API
scripts/run_demo.py             # Bộ chạy local
```

Thanh toán hiện được thu ngân xác nhận thủ công; chưa tích hợp ngân hàng, hóa đơn điện tử hoặc máy in vật lý.
