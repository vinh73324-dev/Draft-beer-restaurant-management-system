# Hệ thống quản lý phục vụ bàn nhà hàng bia hơi

Đồ án môn **Phân tích và thiết kế hệ thống thông tin (PTTKHT)**. Sản phẩm kết nối phần bàn/ca của Tuyến, thực đơn/gọi món của Vinh và phục vụ/sự cố/thanh toán của QAnh trong **một frontend, một backend và một database**.

![Giao diện chọn món và phiếu nháp](docs/screenshots/menu-desktop.jpg)

## Các module

| Module | Chức năng chính | Ranh giới phân công |
|---|---|---|
| Tài khoản và phân quyền | Đăng nhập, logout, hết hạn, quyền theo vai trò/khu vực | Tuyến / nền tảng chung |
| Ca và bàn phục vụ | Nhận ca, xem/lọc bàn, mở phiên, chuyển/gộp, kết thúc/dọn | Tuyến |
| Thực đơn và gọi món | Tìm món, giỏ nháp, lưu/gửi/gọi thêm, đổi/hủy, giá snapshot | Vinh |
| Phục vụ và sự cố | Tiến độ bếp/quầy, giao đủ, món sai/thiếu/chậm/hết, chăm sóc | QAnh / hợp đồng với Vinh |
| Tạm tính và thu ngân | Tổng các lượt, yêu cầu, đối soát, xác nhận/từ chối đúng quyền | QAnh |
| Bàn giao ca | Gửi → người nhận xác nhận; kiểm lại snapshot, giữ công việc tồn | Tuyến |
| Báo cáo và lịch sử | Phiên/khách/trạng thái bàn, yêu cầu mở, xuất CSV, lịch sử | Tích hợp chung |

Các tên thành viên mô tả phần việc, không phải ba loại tài khoản. Vai trò hệ thống là WAITER, CASHIER, KITCHEN và BAR. Xem [bản đồ module](docs/module-map.md) và [truy vết 24 UC](docs/implementation-trace.csv).

## Mở dự án trong VS Code

Clone repo rồi mở **thư mục gốc có backend/, frontend/ và README này**:

```powershell
git clone https://github.com/vinh73324-dev/Draft-beer-restaurant-management-system.git
cd Draft-beer-restaurant-management-system
code .
```

Repo gợi ý extension Python, Pylance, Black và Prettier; không tự cài extension.

## Cài và chạy

Yêu cầu: **Python 3.12+**, **Node.js 24** (runtime đã kiểm tra), Internet ở lần cài đầu. MySQL 8.4 là đích database; SQLite hỗ trợ xem nhanh.

**1. Build giao diện** — chạy từ thư mục gốc:

```powershell
cd frontend
npx --yes pnpm@11.25.0 install --frozen-lockfile
npx --yes pnpm@11.25.0 build
cd ..
```

**2. Chạy demo:**

```powershell
python run_demo.py
```

Nhập mật khẩu demo ít nhất 10 ký tự. Script tạo backend/.venv, cài requirements.lock.txt, migrate và seed database mới, mở giao diện tại **http://127.0.0.1:5173**. Giữ terminal mở; Ctrl+C dừng hai process con. Sau khi build, có thể dùng START-DEMO.cmd thay lệnh Python. Không cần đổi ExecutionPolicy của Windows.

Tài khoản seed: `tuyen`, `vinh`, `qanh` (WAITER); `thungan` (CASHIER); `bep` (KITCHEN); `quay` (BAR). Mật khẩu là giá trị đã nhập khi seed. Seed không ghi đè tài khoản đã có; nhập mật khẩu khác ở lần chạy sau không đổi mật khẩu cũ. Dữ liệu nhân viên/thực đơn/bàn là minh họa.

Nếu cổng bận: `python run_demo.py --api-port 8010 --web-port 5178`. Không tự dừng process khác.

## Chạy với MySQL

Tạo database riêng mới, charset utf8mb4, và user đủ quyền trên database đó. Điền URL thật tại biến môi trường hoặc sao chép `backend/.env.example` thành `.env`. Không đưa .env vào Git.

```powershell
$env:DATABASE_URL='mysql+pymysql://USER:PASSWORD@127.0.0.1:3306/pttkht_demo?charset=utf8mb4'
python run_demo.py
```

URL-encode ký tự đặc biệt trong password. Baseline Alembic dành cho DB mới; không trỏ vào DB có dữ liệu nhóm/V6 để tự chuyển schema. Nếu cấu hình .env, app chỉ đọc whitelist biến, không chạy nội dung như shell.

## Phát triển và kiểm thử

- Frontend: trong `frontend/`, chạy `npx pnpm@11.25.0 dev` (Vite proxy API mặc định 8000); `build`; `test`.
- Backend: trong `backend/`, tạo venv, `python -m pip install -r requirements.lock.txt`, đặt DATABASE_URL/DEMO_PASSWORD; `python -m alembic upgrade head`, `python scripts/seed.py`, `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`.
- Backend tests: kích hoạt venv rồi `python -m pytest -q` trong backend. Mặc định mỗi test dùng SQLite tạm riêng. Muốn MySQL, đặt MYSQL_TEST_URL đến **database chỉ để test, tên bắt đầu pttkht_test**; fixture sẽ drop/create bảng trong DB test đó.
- HTTP E2E: database demo mới có B13/B14/B15 trống, backend đang chạy; đặt DEMO_PASSWORD và E2E_BASE_URL, chạy `python e2e/api_workflow.py` từ root. Không chạy trên dữ liệu thật.

Sau khi tách module: **34/34 MySQL, 34/34 SQLite, 8/8 frontend, TypeScript/build và HTTP E2E đã đạt**. Chi tiết tại [kiểm tra sau tách module](docs/module-validation.md). Repo chỉ giữ báo cáo tự động mới nhất sau khi tách module; có thể chạy lại bằng các lệnh trên.

## Cách đọc mã nguồn

```text
backend/app/
  domain/                       # Entity chia theo staff, tables, menu, orders...
  application/services/         # Luật và điều phối từng nghiệp vụ
  infrastructure/               # DB, transaction, repository, bảo mật
  presentation/api/v1/endpoints/ # Router tương ứng từng module
  presentation/schemas.py        # DTO request dùng chung
  main.py                       # Khởi tạo FastAPI và đăng ký router
frontend/src/
  features/auth, tables, menu, serving, payments, handovers, reports, history/
  components/                   # Badge, Modal, OperationDialog dùng chung
  services/api.ts               # Client HTTP, lỗi, idempotency
  App.tsx                       # Phiên đăng nhập, snapshot và điều hướng
```

Hợp đồng HTTP và schema giữ nguyên khi tách module. Giao dịch vẫn bao phủ các cập nhật nhiều bảng; khóa/idempotency lưu tại backend. `domain/models.py` và `application/services/__init__.py` là điểm import chung để Alembic/công cụ vẽ sơ đồ không bị gãy.

## Tài liệu môn học

- [Kiến trúc](docs/architecture.md), [quyết định nghiệp vụ](docs/decisions.md), [phân quyền](docs/role-matrix.md).
- [Class ↔ code ↔ schema](docs/schema-mapping.md), [OpenAPI](docs/openapi.json), [DDL MySQL](docs/schema.sql).
- [Bộ sơ đồ chỉnh được](docs/so-do/PTTKHT-FullProduct.drawio), [bản xem PDF](docs/so-do/So-do-trien-khai.pdf), [hướng dẫn sơ đồ](docs/diagram-guide.md).
- [Phân công CV/W](docs/delivery-trace.csv), [kịch bản demo/bảo vệ](docs/demo-guide.md), [nguồn tham khảo](docs/references.md).
- [Quy ước commit](docs/git-workflow.md), [kết quả kiểm tra](docs/module-validation.md), [giới hạn](docs/known-limitations.md).

Đây là sản phẩm đồ án local, chưa tích hợp ngân hàng/hóa đơn điện tử/máy in vật lý. Lỗi API tại input hiện có một phần thông báo chung trong form. Không công bố là hệ thống production. Repo không chứa DB chạy, token, .env, dependencies hay thư mục dist; build chúng từ lockfile theo hướng dẫn.
