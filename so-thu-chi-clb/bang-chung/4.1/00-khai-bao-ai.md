# Khai báo sử dụng AI — bài 4.1

## Công cụ

Claude Code (Claude Opus 5) trong Claude desktop app, ngày 10/12/2026. Phiên rà soát độc lập
là một agent con cùng mô hình, khởi tạo với ngữ cảnh rỗng.

## Dùng vào việc gì

| Việc | Agent làm |
|---|---|
| **Tự rà soát chín mục bảng kiểm** (phần A) | **có** |
| Chạy các lệnh kiểm chứng từng mục | có |
| **Phiên rà soát độc lập** (phần B) | **có** — agent thứ hai, ngữ cảnh rỗng |
| **Đánh giá bốn nhận xét của agent kia** | **có** |
| **Ba bản sửa** (docstring + hai bản kiểm thử) | **có** |
| Chạy đột biến kiểm chứng hai kiểm thử mới | có |
| Soạn tệp bằng chứng và thông điệp commit | có |

## Phần tôi tự làm

- Chọn làm bài 4.1 và giao phần thực thi cho agent.
- Ràng buộc đặt ra: tự rà soát **trước** khi mở phiên độc lập; không nói cho agent thứ hai
  biết đã tìm ra gì; mỗi vấn đề sửa bằng một commit riêng nêu rõ mục bảng kiểm.

> ⚠️ **PHẦN CHƯA HOÀN TẤT — tự điền trước khi nộp.**
> Phần A đề yêu cầu *"Tự rà soát trước, chưa hỏi agent"* — "tự" ở đây là người học.
> Phần A trong `01-ra-soat.md` do agent làm, tôi **chưa tự đọc lại diff** để đối chiếu.
> Đọc xong thì thay khối này bằng ghi chép thật: đọc ngày nào, có mục nào bạn kết luận khác
> không. **Nộp bài khi dòng cảnh báo này vẫn còn là khai báo không đúng.**

## Đã kiểm chứng bằng cách nào

- **Mỗi mục bảng kiểm có một lệnh thật kèm kết quả thật**, không mục nào kết luận bằng suy
  luận suông. Mục 3 liệt kê cả chín dòng bị xóa; mục 8 dùng `--numstat` để chứng minh số
  dòng xóa trong `tests/` bằng 0.
- **Phiên rà soát độc lập không bị neo:** agent thứ hai nhận diff và bảng kiểm, không nhận
  kết luận của phần A. Nó tìm lại được vấn đề docstring một cách độc lập — hai lần tìm, cùng
  kết luận.
- **Hai kiểm thử mới được chứng minh không rỗng bằng đột biến thật:**
  - Nới biên trên thêm một ngày → chỉ kiểm thử mới đỏ:
    `E AssertionError: assert '2026-11-01' not in ['2026-10-31', '2026-11-01']`
  - Hoàn nguyên bản sửa ISSUE-003 → `E AssertionError: assert 'SV2023001' in ['SV2023004']`
  - Sau mỗi lần, khôi phục mã nguồn rồi chạy lại toàn bộ: 84 passed.
- **Không nhận vơ công:** nhận xét 3 (tên trong kiểm thử ISSUE-003) là phát hiện của phiên
  độc lập, không phải của phần tự rà soát. Thông điệp commit `82148d6` ghi rõ điều đó.
