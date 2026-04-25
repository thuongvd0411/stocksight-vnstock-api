# StockSight Data API (Vnstock)

Đây là lớp API trung gian (Microservice) được viết bằng Python (FastAPI) có nhiệm vụ giao tiếp trực tiếp với thư viện `vnstock` để lấy dữ liệu chứng khoán Việt Nam và cung cấp lại cho Frontend React/NodeJS của StockSight thông qua các REST API tiêu chuẩn.

## Tại sao cần API này?

Thay vì sử dụng các ngôn ngữ không chuyên về dữ liệu như PHP/Javascript để tự gọi và phân giải các luồng dữ liệu chứng khoán thô phức tạp, API này sử dụng Python và Pandas để parse, chuẩn hóa và đóng gói thành dữ liệu JSON sạch. Frontend Webapp chỉ việc hiển thị.

## Yêu cầu

- Python 3.9+
- Khuyến nghị dùng môi trường ảo (virtual environment)

## Cách chạy cục bộ (Local)

1. **Tạo môi trường ảo:**
   ```bash
   python -m venv venv
   ```

2. **Kích hoạt môi trường ảo:**
   - Trên Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Trên macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

3. **Cài đặt thư viện:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Khởi động Server:**
   ```bash
   uvicorn main:app --reload --port 8000
   ```

5. **Mở tài liệu API:**
   Truy cập `http://localhost:8000/docs` trên trình duyệt để xem giao diện Swagger UI và thử nghiệm API.

## Cách Deploy lên Render.com (Miễn phí)

1. Đẩy thư mục `vnstock-api` này lên một kho lưu trữ GitHub riêng (ví dụ: `stocksight-vnstock-api`).
2. Đăng nhập vào Render.com -> Tạo một **Web Service** mới.
3. Chọn kho lưu trữ GitHub vừa đẩy lên.
4. Render sẽ tự động nhận diện đây là ứng dụng Python.
5. Cấu hình:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
6. Bấm Deploy và đợi hoàn tất.
7. Bạn sẽ nhận được URL dạng `https://your-app-name.onrender.com`. Hãy copy URL này dán vào biến môi trường `VITE_VNSTOCK_API_URL` bên ứng dụng Webapp React.
