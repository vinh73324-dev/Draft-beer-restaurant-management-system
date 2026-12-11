# Nhậu Tự Do — Quản lý nhà hàng

Ứng dụng quản lý bàn, gọi món, phục vụ, thanh toán và bàn giao ca. Backend dùng FastAPI, SQLAlchemy và Alembic; frontend dùng React, TypeScript và Vite. Hỗ trợ MySQL và SQLite.

## Chức năng

- Đăng nhập theo bốn nhóm nghiệp vụ: phục vụ, chế biến, thu ngân và quản lý. Chế biến gồm trạm bếp và quầy đồ uống.
- Nhận ca, mở bàn, chuyển bàn, gộp bàn, kết thúc và dọn bàn.
- Tìm món, lưu phiếu nháp, gửi món, gọi thêm, đổi và hủy món.
- Theo dõi tiến độ phục vụ, xử lý sự cố và yêu cầu chăm sóc.
- Tạm tính, đối soát thanh toán và bàn giao ca hai bước.
- Xem báo cáo ca, xuất CSV và tra cứu lịch sử thao tác.
- Quản lý chỉnh thực đơn, thông tin bàn trống, tên/quyền/khu vực nhân viên và ghi nhận kết quả xử lý sự cố.

## Vai trò và phạm vi

| Vai trò | Màn hình đầu tiên | Trách nhiệm |
|---|---|---|
| Phục vụ | Sơ đồ bàn | Nhận ca, gọi/giao món và chăm sóc bàn được phân công; gửi yêu cầu thu ngân |
| Chế biến · Bếp | Phiếu chế biến | Xử lý món ăn đã gửi tới bếp, cập nhật tiến độ và báo hết món |
| Chế biến · Quầy đồ uống | Quầy đồ uống | Xử lý đồ uống tại quầy; không xem giá, thanh toán hoặc báo cáo tài chính |
| Thu ngân | Yêu cầu thanh toán | Đối chiếu và xác nhận số tiền thực nhận; xem báo cáo |
| Quản lý | Vận hành Nhậu Tự Do | Chỉnh danh mục hiện có, phân công nhân viên, xử lý sự cố và xem báo cáo; không xác nhận thu tiền |

Bếp và quầy dùng chung màn hình chế biến, giữ mã quyền riêng để giới hạn trạm. Khách hàng là actor nghiệp vụ, chưa có tài khoản hoặc ứng dụng đặt món riêng. Mỗi tài khoản hiện có một vai trò; không gộp quản lý với thu ngân.

Đổi giá chỉ áp dụng cho lượt gọi mới, giữ đơn giá đã lưu trên món cũ. Chỉ sửa thông tin bàn khi bàn trống. Nhân viên phải bàn giao và kết thúc ca trước khi đổi quyền/khu vực hoặc khóa tài khoản; phiên đăng nhập cũ sẽ hết hiệu lực. Quản lý không thể tự đổi quyền hoặc khóa chính mình.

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
| `quanly` | Quản lý |

Mật khẩu là giá trị đã nhập khi tạo dữ liệu mẫu. Chạy lại seed không thay mật khẩu tài khoản đã tồn tại.

Với database đã có dữ liệu từ phiên bản cũ, seed không tự thêm hoặc nâng quyền tài khoản. Trong thư mục `backend/`, đặt `DATABASE_URL` tới database cần dùng, kích hoạt virtualenv rồi chạy `python scripts/create_manager.py` để tạo tài khoản quản lý mới. Công cụ hỏi mật khẩu riêng, không sửa tài khoản cũ hoặc tạo lại database.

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
