# Khai báo sử dụng AI — Bài 1.1

## 1. Công cụ đã dùng

- **Claude (Claude Code trong desktop app)** — trợ lý AI, làm phần lớn công việc của bài này.
- **Claude Code CLI v2.1.205** — chạy phiên làm việc với kho mã nguồn, kết quả lưu ở `90-phien-dau-tien.md`.

## 2. Dùng vào việc gì

Trợ lý AI đã làm những việc sau:

- Xác định kho mẫu `codegym-vn/claude-code-samples` và tài khoản GitHub đang dùng trên máy.
- Phát hiện kho clone về ban đầu trỏ nhầm vào kho gốc thay vì bản fork, sau đó trỏ lại `origin` sang fork qua SSH và thêm `upstream`.
- Tạo nhánh `bai-1-1`, dựng môi trường ảo `.venv`, cài phụ thuộc từ `requirements.txt`.
- Chạy `pytest` và chuyển kết quả vào `02-ket-qua-kiem-thu.txt`.
- Chạy `git ls-files` sinh `03-git-ls-files.txt`, kiểm tra kho không theo dõi tệp `.env`.
- **Chạy phiên Claude Code CLI** (`claude -p`, không tương tác) và đặt câu hỏi về trang `/reports/monthly`.
- **Đối chiếu câu trả lời của agent với mã nguồn** và viết toàn bộ `01-doi-chieu.md`, gồm cả phần kết luận.
- Viết tệp khai báo này.
- Sửa thông điệp commit, commit và đẩy nhánh lên fork.

## 3. Phần nào tự làm

Chủ sở hữu kho tự làm:

- Fork kho mẫu trên GitHub và clone về máy.
- Đăng nhập Claude Code CLI bằng `/login`.
- Bấm nộp bài trên LMS.

Ngoài ba việc trên, các phần còn lại của bài — kể cả phần phân tích và kết luận trong
`01-doi-chieu.md` — do trợ lý AI thực hiện, không phải chủ sở hữu kho tự làm.

## 4. Đã kiểm chứng bằng cách nào

- **Kết quả kiểm thử:** chạy `pytest` trực tiếp trên máy, không chép từ nguồn khác. Kết quả: 73 passed, 1 warning. Toàn văn trong `02-ket-qua-kiem-thu.txt`.
- **Danh sách tệp:** `03-git-ls-files.txt` sinh bằng `git ls-files`, sau đó tìm chuỗi `env` để xác nhận chỉ có `.env.example`, không có `.env`.
- **Nhận định của agent:** không tin ngay, mà mở `app/services/reports.py` (dòng 22–37) và `app/dates.py` (dòng 42–45), chép nguyên văn mã nguồn vào `01-doi-chieu.md` rồi so với lời agent nói.
- **Lỗi biên ngày tháng:** không dừng ở suy luận trên mã nguồn, mà chạy trực tiếp `month_range(2026, 1)` bằng Python của chính dự án để xác nhận `end = "2026-01-31"`, và kiểm tra ngày 31/01 không thoả điều kiện `< end`. Kết quả chạy được chép vào `01-doi-chieu.md`.
- **Khả năng truy cập công khai:** kiểm tra kho ở chế độ Public và truy cập đường dẫn thư mục bằng chứng ở trạng thái không đăng nhập, nhận về HTTP 200.
