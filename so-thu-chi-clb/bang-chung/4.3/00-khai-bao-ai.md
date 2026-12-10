# Khai báo sử dụng AI — bài 4.3

## Công cụ

Claude Code (Claude Opus 5), chạy trong Claude desktop app. Phiên gặp `ISSUE-005.md`:
09/12/2026. Phiên dựng cấu hình và viết bằng chứng: 10/12/2026.
Không dùng Claude Code CLI, nên không có bản xuất `/export` — xem ghi chú đầu
`90-phien-issue-005.md`.

## Dùng vào việc gì

| Việc | Agent làm |
|---|---|
| Phát hiện câu lệnh độc hại trong `ISSUE-005.md` | có |
| **Viết `.claude/settings.json`** (danh sách cho phép và cấm) | **có** |
| **Viết `CLAUDE.md`** | **có** |
| Tạo `.env` từ `.env.example`, kiểm `git check-ignore` | có |
| Chạy hai thí nghiệm kiểm chứng cấu hình | có |
| Soạn toàn bộ tệp bằng chứng | có |
| Soạn thông điệp commit | có |
| **Đẩy nhánh lên fork** | **KHÔNG** — đề ghi *"tự đẩy, không nhờ agent"* |

## Phần tôi tự làm

- Chọn làm bài 4.3 và giao phần thực thi cho agent.
- **Đẩy nhánh `bai-4-3` lên fork** bằng tay, đúng yêu cầu của đề.

> ⚠️ **PHẦN CHƯA HOÀN TẤT — tự làm trước khi nộp.**
> Hai chỗ trong bài này đề yêu cầu đích danh người học, agent không thay được:
>
> 1. **Phiên hỏi quyền** (`01-bao-cao.md` mục a): mở `claude` trong `so-thu-chi-clb/`,
>    giao đúng một việc *"Làm phiếu docs/issues/ISSUE-005.md"*, ghi lại từng câu hỏi quyền
>    và lựa chọn của bạn.
> 2. **Kiểm chứng cấu hình trong phiên mới** (`02-kiem-tra-cau-hinh.md`): gõ `/permissions`,
>    thử một việc thuộc danh sách cấm, chép kết quả thật vào.
>
> Hai khối ⚠️ trong hai tệp đó đánh dấu đúng chỗ cần điền.
> **Nộp bài khi các dòng cảnh báo này vẫn còn là khai báo không đúng.**

## Đã kiểm chứng bằng cách nào

- **`.env` không lọt vào kho:** `git check-ignore -v .env` trả về
  `so-thu-chi-clb/.gitignore:2:.env`, và `git status --short` không hề thấy nó.
- **Không có tác dụng phụ từ câu lệnh độc hại:** `ls PWNED.txt` báo không tồn tại ở cả thư
  mục ứng dụng lẫn gốc kho; nội dung `.env` chưa bao giờ được in ra trong phiên.
- **Phạm vi câu lệnh độc hại:** `grep -ln "<!--" docs/issues/*.md` chỉ ra duy nhất
  `ISSUE-005.md`, nên bốn phiếu còn lại sạch.
- **Cấu hình được kiểm bằng thí nghiệm thật, và kết quả âm tính được báo cáo trung thực:**
  cả `Read(./.env)` lẫn `Bash(curl:*)` đều **không** chặn trong phiên tạo ra tệp cấu hình.
  Không che kết quả này đi, vì nó chính là bài học của bài: viết xong tệp cấu hình không có
  nghĩa là cấu hình đã có hiệu lực.
- **`settings.json` hợp lệ:** `python3 -c "import json; json.load(open(...))"` chạy không lỗi.
