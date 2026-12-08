# Khai báo sử dụng AI — Bài 1.1

## 1. Công cụ đã dùng

- **Claude (Claude Code, giao diện desktop app)** — phiên hỗ trợ chuẩn bị kho và dựng thư mục bằng chứng.
- **Claude Code CLI** (`claude`, bản cài qua Homebrew) — phiên làm việc đầu tiên với kho mã nguồn, xuất ra `90-phien-dau-tien.md`.

## 2. Dùng vào việc gì

- Dò tìm kho mẫu `codegym-vn/claude-code-samples` và xác định tài khoản GitHub đang dùng trên máy.
- Tạo nhánh `bai-1-1`, dựng môi trường ảo `.venv`, cài phụ thuộc từ `requirements.txt`.
- Chạy `pytest` và chuyển kết quả vào `02-ket-qua-kiem-thu.txt`.
- Chạy `git ls-files` sinh `03-git-ls-files.txt`, kiểm tra kho không theo dõi tệp `.env`.
- Soạn bố cục cho tệp khai báo này và cho `01-doi-chieu.md`.
- <!-- TODO: bổ sung những việc bạn nhờ agent làm trong phiên Claude Code CLI, ví dụ: nhờ agent mô tả một trang của ứng dụng -->

## 3. Phần nào tự làm

- Fork kho mẫu và clone về máy.
- Chạy phiên Claude Code CLI đầu tiên, đặt câu hỏi cho agent và xuất phiên bằng `/export`.
- Chọn nhận định của agent để đối chiếu, tự mở tệp mã nguồn đọc và tự rút ra kết luận đúng/sai trong `01-doi-chieu.md`.
- Kiểm tra lại `03-git-ls-files.txt` bằng mắt để xác nhận không có `.env`.
- Đọc lại bản xuất phiên và xoá thông tin cá nhân trước khi commit.
- <!-- TODO: thêm/bớt cho khớp với thực tế bạn đã làm -->

## 4. Đã kiểm chứng bằng cách nào

- **Kết quả kiểm thử:** chạy `pytest` trực tiếp trên máy, không chép từ nguồn khác. Kết quả: 73 test passed, 1 warning. Toàn văn trong `02-ket-qua-kiem-thu.txt`.
- **Danh sách tệp:** `03-git-ls-files.txt` sinh bằng `git ls-files`, sau đó tìm chuỗi `env` để xác nhận chỉ có `.env.example`, không có `.env`.
- **Nhận định của agent:** không tin ngay, mà mở đúng tệp và số dòng được nêu, chép nguyên văn mã nguồn vào `01-doi-chieu.md` rồi tự so sánh với lời agent nói.
- <!-- TODO: nếu bạn có kiểm chứng thêm cách nào khác thì ghi vào đây -->
