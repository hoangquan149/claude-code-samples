# Khai báo sử dụng AI — bài 3.1

## Công cụ

Claude Code (Claude Opus 5), chạy trong Claude desktop app, phiên ngày 09–10/12/2026.

## Dùng vào việc gì

Agent làm những việc sau trong bài này:

| Việc | Agent làm |
|---|---|
| Đọc ba phiếu `docs/issues/ISSUE-001..003.md` | có |
| Tra mã nguồn, chẩn đoán nguyên nhân từng lỗi | có |
| **Viết ba tệp `tests/test_issue_001..003.py`** | **có** |
| Chạy kiểm thử, xác nhận đỏ vì `AssertionError` | có |
| **Sửa mã nguồn trong `app/`** | **có** |
| Chạy toàn bộ `pytest`, sinh các tệp bằng chứng `.txt` | có |
| Soạn thông điệp commit | có |

## Phần tôi tự làm

- Quyết định làm bài này, chọn thứ tự ba phiếu, và chọn giao phần viết kiểm thử cho agent
  thay vì tự viết — đề 14114/14115 cho phép cách này, kèm điều kiện tôi đọc từng `assert`
  trước khi chấp nhận.
- Yêu cầu agent không được sửa bất kỳ kiểm thử nào đã có, và chỉ sửa trong `app/`.

> ⚠️ **PHẦN CHƯA HOÀN TẤT — tự điền trước khi nộp.**
> Tại thời điểm commit này tôi **chưa đọc duyệt từng `assert`** trong ba tệp kiểm thử;
> tôi giao cho agent viết trong lúc đang bận việc khác và dự định đọc lại sau.
> Khi đã đọc xong, sửa dòng này thành ghi chép thật: đã đọc ngày nào, có sửa gì không,
> có `assert` nào tôi thấy chưa chạm đúng điều phiếu mô tả không.
> **Nộp bài khi dòng cảnh báo này vẫn còn là khai báo không đúng.**

## Đã kiểm chứng bằng cách nào

- Mỗi tệp kiểm thử được chạy **trước** khi sửa mã nguồn, và kết quả đỏ lưu nguyên văn vào
  `03-issue-001-do.txt`, `04-issue-002-do.txt`, `05-issue-003-do.txt`. Đã mở từng tệp xác nhận
  đỏ vì `AssertionError` trên dữ liệu của phiếu, **không phải** vì lỗi gõ hay lỗi import.
- Mỗi tệp kiểm thử được **commit trước** commit sửa mã nguồn tương ứng; thứ tự này đọc được
  trong `07-git-log.txt`.
- Sau mỗi bản sửa, chạy **toàn bộ** bộ kiểm thử chứ không chỉ kiểm thử mới:
  73 (ban đầu) → 77 → 79 → 82, không có kiểm thử cũ nào chuyển đỏ.
- `git diff main...HEAD -- tests` chỉ chứa **ba tệp mới thêm**, không có một dòng nào sửa
  kiểm thử đã có. Xem `08-diff.txt`.
- Mỗi tệp kiểm thử có ít nhất một **đối chứng dương** — một phép so trên trường hợp hiện
  đang chạy đúng — để bản sửa không thể làm xanh bằng cách phá vế còn lại.
