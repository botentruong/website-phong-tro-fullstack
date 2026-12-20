# Trọ Tốt Đà Nẵng — Website quản lý phòng trọ sinh viên

Full-stack project theo báo cáo đồ án: React 18 + Vite + Tailwind CSS, FastAPI + SQLAlchemy 2.0, PostgreSQL/SQLite, JWT HS256, bcrypt và RBAC.

## Chạy nhanh (Windows / macOS / Linux)

### 1. Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate | macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Mặc định SQLite local. Muốn PostgreSQL: copy .env.example thành .env và đặt DATABASE_URL.
python seed.py
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

### 2. Frontend (terminal mới)
```bash
cd frontend
npm install
npm run dev
```
Mở http://localhost:5173. API mặc định tại http://localhost:8000. Có thể đặt `VITE_API_URL` trong `frontend/.env`.

### 3. PostgreSQL bằng Docker (tùy chọn)
```bash
docker compose up --build
```

## Tài khoản demo
Mật khẩu cho cả 3 tài khoản: `123456`
- Sinh viên: `sinhvien@gmail.com`
- Chủ trọ: `chutro@gmail.com`
- Admin: `admin@gmail.com`

Seed tạo 6 khu vực và 6 tin phòng mẫu tại Đà Nẵng. Backend dùng SQLite nếu không cấu hình DATABASE_URL.

## Chức năng
- Khách/Sinh viên: tìm kiếm theo từ khóa, khu vực, giá, diện tích, trạng thái; xem chi tiết; lưu yêu thích; đặt lịch xem phòng và theo dõi phản hồi; liên hệ chủ trọ.
- Chủ trọ: tạo/sửa tin, tải nhiều ảnh, cập nhật còn trống/đã thuê, xử lý lịch hẹn. Tin mới ở trạng thái `cho_duyet`; tin bị từ chối khi sửa sẽ quay lại hàng chờ.
- Admin: thống kê, duyệt/từ chối tin (bắt buộc lý do), quản lý tài khoản và khu vực.

## API
Các nhóm endpoint `/api/auth`, `/api/rooms`, `/api/bookings`, `/api/favorites`, `/api/admin`; endpoint kiểm tra `/api/health`. Swagger tại `/docs`.

## Lưu ý triển khai
- Đổi `SECRET_KEY`, mật khẩu PostgreSQL, cấu hình CORS và HTTPS trước khi public.
- File upload lưu cục bộ trong `backend/uploads`; nên chuyển sang object storage khi triển khai thật.
- Bộ test hiện có smoke tests; cần bổ sung bộ kiểm thử nghiệp vụ đầy đủ trước khi nghiệm thu.
- Số endpoint theo bảng báo cáo được nhóm route admin mô tả theo các đường dẫn đại diện; implementation có các thao tác chi tiết tương ứng.
