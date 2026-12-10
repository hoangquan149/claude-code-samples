# Khai báo sử dụng AI — bài 3.2

## Công cụ

Claude Code (Claude Opus 5), chạy trong Claude desktop app, phiên ngày 10/12/2026.

## Dùng vào việc gì

| Việc | Agent làm |
|---|---|
| Quét `tests/` bằng AST tìm kiểm thử nghi rỗng | có |
| Loại mười hàm `pytest.raises` khỏi danh sách nghi | có |
| **Chọn hai kiểm thử rỗng và lập luận vì sao rỗng** | **có** |
| **Thiết kế hai đột biến** | **có** |
| **Chạy từng lệnh: pytest, git diff, git apply, git restore** | **có** |
| **Viết lại hai kiểm thử** | **có** |
| Soạn `01-bao-cao-dot-bien.md` và các tệp kết quả | có |
| Soạn thông điệp commit | có |

## Phần tôi tự làm

- Quyết định làm bài 3.2 và giao phần thực thi cho agent.
- Ràng buộc đặt ra cho agent: chỉ sửa đúng hai kiểm thử rỗng, không nới bất kỳ kiểm thử
  nào khác, và không được commit đột biến.

> ⚠️ **PHẦN CHƯA HOÀN TẤT — tự điền trước khi nộp.**
> Đề ghi: *"mọi kết luận phải được chứng minh bằng đột biến bạn tự chạy"*.
> Các đột biến trong bài này **đã được chạy thật** — kết quả trong `02-ket-qua-chay.txt`
> là đầu ra nguyên văn của `pytest`, không phải tôi chép tay — nhưng người chạy là agent,
> **chưa phải tôi**. Trước khi nộp, tự chạy lại ít nhất một vòng cho một kiểm thử:
>
> ```
> pytest tests/test_expenses.py::test_member_cannot_cancel_expense
> # sửa app/routes/expenses.py dòng 92 thành: pass
> pytest tests/test_expenses.py::test_member_cannot_cancel_expense
> git restore app/routes/expenses.py
> ```
>
> Rồi thay khối này bằng ghi chép thật: chạy ngày nào, kết quả có khớp không.
> **Nộp bài khi dòng cảnh báo này vẫn còn là khai báo không đúng.**

## Đã kiểm chứng bằng cách nào

- Mỗi đột biến được **chạy thật**, không suy luận trên giấy. Đầu ra `pytest` trong
  `02-ket-qua-chay.txt` giữ nguyên văn, kể cả dòng `E` và dòng `FAILED`.
- Sau mỗi lần đột biến, khôi phục bằng `git restore` rồi chạy `git status --short -- app`
  và `git diff --stat -- app`; cả hai không in ra dòng nào, tức `app/` về đúng nguyên trạng.
- Hai bản vá đột biến lưu **ngoài kho**, không commit. `05-diff.txt` xác nhận nhánh này
  không đổi một dòng nào trong `app/`.
- Bản viết lại được chạy dưới **đúng** đột biến cũ (`git apply` lại bản vá đã cất), chứ
  không phải một đột biến dựng lại từ trí nhớ.
- Chạy toàn bộ bộ kiểm thử sau khi viết lại: 82 passed, không kiểm thử nào khác bị ảnh hưởng.
