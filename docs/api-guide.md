# Hợp đồng API thực tế

Swagger ở `/docs` của backend đang chạy; JSON trong openapi.json. Mọi mutation ngoài login cần Bearer và Idempotency-Key; body có expected_version ở các thao tác trên phiên/bàn. Workspace là snapshot đọc chung, không phải API giả.

| HTTP | Đường dẫn |
|---|---|
| GET | `/health` |
| POST | `/api/v1/auth/login` |
| GET | `/api/v1/auth/me` |
| POST | `/api/v1/auth/logout` |
| GET | `/api/v1/workspace` |
| POST | `/api/v1/shifts/receive` |
| POST | `/api/v1/tables/{tid}/open` |
| POST | `/api/v1/sessions/{sid}/transfer` |
| POST | `/api/v1/sessions/{sid}/merge` |
| POST | `/api/v1/sessions/{sid}/orders` |
| POST | `/api/v1/orders/{oid}/send` |
| POST | `/api/v1/items/{iid}/change` |
| POST | `/api/v1/items/{iid}/prepare` |
| POST | `/api/v1/items/{iid}/serve` |
| POST | `/api/v1/sessions/{sid}/tasks` |
| POST | `/api/v1/tasks/{tid}/resolve` |
| POST | `/api/v1/sessions/{sid}/payment-request` |
| POST | `/api/v1/sessions/{sid}/cancel-payment` |
| POST | `/api/v1/payments/{pid}/review` |
| POST | `/api/v1/sessions/{sid}/close` |
| POST | `/api/v1/tables/{tid}/clean` |
| POST | `/api/v1/handovers` |
| POST | `/api/v1/handovers/{hid}/accept` |
| POST | `/api/v1/handovers/{hid}/cancel` |
| GET | `/api/v1/reports/shift` |

Mã phản hồi: 401 đăng nhập/hết hạn; 403 sai vai trò/khu vực/chủ phiên; 404 không có đối tượng; 409 trạng thái/version/key xung đột; 422 input/điều kiện số lượng; 503 DB chưa sẵn sàng. Không trả SQL exception cho UI.

Cùng key + actor + path + body trả lại kết quả cũ. Không dùng lại key cho payload khác. Khi không biết server đã lưu hay chưa, tải lại kiểm tra trước khi tạo ý định mới. Lỗi mạng không là thành công.
