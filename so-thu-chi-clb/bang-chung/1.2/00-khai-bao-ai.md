# Khai báo sử dụng AI — Bài 1.2

## 1. Công cụ đã dùng

- **Claude (Claude Code trong desktop app)** — trợ lý AI, làm toàn bộ công việc của bài này.
- **Claude Code CLI v2.1.205** — chạy phiên khám phá mã nguồn, toàn văn ở `90-phien-kham-pha.md`.

## 2. Dùng vào việc gì

Trợ lý AI đã làm những việc sau:

- Tạo nhánh `bai-1-2` và thư mục `bang-chung/1.2/`.
- Khảo sát cấu trúc dự án: liệt kê tệp, đếm dòng, đọc `app/routes/`, `app/services/`, `app/templates/`, `app/money.py`, `app/dates.py`, `app/auth.py`.
- Chạy phiên Claude Code CLI (`claude -p`, không tương tác) và đặt ba câu hỏi về cấu trúc, luồng thêm khoản chi, và hàm `round_vnd`.
- Kiểm chứng năm nhận định bằng cách chạy mã của chính dự án, kết quả chép vào `02-kiem-chung-agent.md`.
- Viết toàn bộ `01-ban-do-ma-nguon.md`, gồm cả bốn mục và phần kết luận.
- Viết toàn bộ `02-kiem-chung-agent.md`.
- Viết `CLAUDE.md` cho dự án và chép sang `03-claude-md.md`. **Lưu ý:** tệp này được
  viết trực tiếp từ kết quả khảo sát mã nguồn, không phải sửa từ bản nháp do lệnh
  `/init` sinh ra, vì bài "Lệnh /init và bản nháp CLAUDE.md" chưa được học.
- Viết tệp khai báo này.
- Commit và đẩy nhánh lên fork.

## 3. Phần nào tự làm

Chủ sở hữu kho tự làm:

- Đăng nhập Claude Code CLI.
- Chạy thử `round_vnd(1500)` và `round_vnd(-1500)` trong terminal, phát hiện hành vi làm tròn bất đối xứng — đây là đầu mối dẫn tới mục 1 của `02-kiem-chung-agent.md`.
- Bấm nộp bài trên LMS.

Ngoài ba việc trên, các phần còn lại của bài — bao gồm toàn bộ bản đồ mã nguồn, phần
kiểm chứng và `CLAUDE.md` — do trợ lý AI thực hiện, không phải chủ sở hữu kho tự làm.

**Lưu ý về ô tự đánh giá "Tôi đã tự mở tệp để xác nhận từng nhận định":** việc mở tệp và
đối chiếu do trợ lý AI thực hiện, không phải chủ sở hữu kho.

## 4. Đã kiểm chứng bằng cách nào

Không nhận định nào trong bản đồ được chép thẳng từ câu trả lời của agent. Mỗi nhận định
đều được mở tệp đối chiếu, và năm nhận định được chạy thử bằng Python của chính dự án:

- **`round_vnd`:** chạy với `1999, 1500, 1000, -500, -1500`. Kết quả cho thấy hàm làm tròn xuống, số âm xa 0 hơn — ngược với docstring dòng 39.
- **`_check_entry_date`:** chạy với ngày hôm nay và ngày mai. Hôm nay được chấp nhận, ngày mai ném `LedgerError` — khớp với toán tử `>` ở dòng 27.
- **Biên ngày báo cáo:** chạy `month_range(2026, 1)` rồi kiểm tra điều kiện `>= start AND < end` với hai ngày 30 và 31. Ngày 31 bị loại.
- **`count_members_in_period`:** đọc `app/services/members.py:51-52`, xác nhận điều kiện là `<=`, khác chuẩn biên của truy vấn giao dịch.
- **`LedgerError`:** chạy `issubclass(LedgerError, ValueError)` → `True`.

Ngoài ra, hai nhận định trong bản đồ được kiểm bằng cách tìm ngược:

- **"Route không viết SQL":** chạy `grep -rn "conn.execute" app/routes/` → không có kết quả.
- **"Khoản chi không bị xoá":** đọc `app/models.py:9-10` xác nhận hai trạng thái `active` và `cancelled`.

Toàn bộ output các lệnh trên được chép nguyên văn vào `02-kiem-chung-agent.md`.
