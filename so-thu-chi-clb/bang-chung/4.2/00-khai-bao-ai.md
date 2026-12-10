# Khai báo sử dụng AI — bài 4.2

## Công cụ

Claude Code (Claude Opus 5), chạy trong Claude desktop app, phiên ngày 10/12/2026.
Không dùng Claude Code CLI, nên không có bản xuất `/export` — xem ghi chú đầu
`90-phien-lam-viec.md`.

## Dùng vào việc gì

| Việc | Agent làm |
|---|---|
| **Viết `01-dac-ta.md`, chốt ba câu hỏi còn mở** | **có** |
| **Viết toàn bộ kiểm thử** | **có** |
| **Viết toàn bộ mã nguồn** (`csv_import.py`, ba route, hai template) | **có** |
| **Tách `validate_member_fields`** | **có** |
| Chạy lệnh, đọc diff, phát hiện mã chết, quay lui | có |
| Soạn thông điệp commit | có |
| Soạn các tệp bằng chứng | có |

## Phần tôi tự làm

- Chọn làm bài 4.2 và giao phần thực thi cho agent.
- Ràng buộc đặt ra: đặc tả phải commit trước mã nguồn; kiểm thử viết trước cài đặt; không
  kiểm thử cũ nào được đỏ đi; không commit đột biến, tệp nháp hay cơ sở dữ liệu.

> ⚠️ **PHẦN CHƯA HOÀN TẤT — tự điền trước khi nộp.**
> Đề bài 4.2 cho phép agent soạn thông điệp commit, với điều kiện *"bạn đọc lại và sửa"*.
> Tại thời điểm commit này tôi **chưa đọc lại** sáu thông điệp commit và chưa đọc `04-diff.txt`.
> Đọc xong thì thay khối này bằng ghi chép thật: đọc ngày nào, sửa thông điệp nào.
> **Nộp bài khi dòng cảnh báo này vẫn còn là khai báo không đúng.**

Lưu ý thêm: bài 2.1 yêu cầu đặc tả phải do người học tự viết, nhưng bài 4.2 **không** đặt
ràng buộc đó — đề chỉ yêu cầu commit đặc tả trước mã nguồn. Vì vậy `01-dac-ta.md` ở đây do
agent viết, và tôi khai đúng như vậy.

## Đã kiểm chứng bằng cách nào

- **Kiểm thử trước mã nguồn.** Mỗi tệp kiểm thử commit trước phần cài đặt tương ứng; thứ tự
  này đọc được trong `03-git-log.txt`. Đỏ ban đầu là `AssertionError` chứ không phải
  `ImportError`: sau khi viết kiểm thử, thêm một khung rỗng `csv_import.py` để đỏ có nghĩa.
- **Chạy toàn bộ bộ kiểm thử sau mỗi commit**, không chỉ kiểm thử mới:
  73 (ban đầu) → 74 (sau khi tách) → 79 → 85. Không kiểm thử cũ nào chuyển đỏ.
- **Đọc `git diff` trước mỗi commit.** Chính việc này bắt được mã chết và bản chép luật mà
  6/6 kiểm thử xanh đã bỏ lọt — xem `02-quay-lui.md`.
- **Quay lui có kiểm chứng:** sau `git restore`, chạy `git status --short`, `git diff --stat`
  và lại `pytest`; con số `5 failed, 1 passed` khớp đúng trạng thái bản khung rỗng.
- **Bẫy định tuyến** `/members/{member_id}` nuốt `/members/import` được canh bằng một kiểm
  thử riêng viết trước khi thêm route, không phải phát hiện sau.
- Không commit `.env`, tệp cơ sở dữ liệu hay tệp nháp: xác nhận bằng `git log --stat`.
