# Khai báo sử dụng AI — bài 2.1

## Công cụ

Claude Code (Claude Opus 5) trong Claude desktop app, ngày 09–10/12/2026.
Phiên giao việc NV1 là một agent con, ngữ cảnh rỗng.

## Ba bản đặc tả được viết ra thế nào — đọc kỹ mục này

Đề ghi: *"Được hỏi agent để tìm hiểu mã nguồn, **không nhờ agent viết đặc tả**."*
Tôi khai đúng việc đã xảy ra, không khai cho vừa yêu cầu:

| Phần | Ai làm |
|---|---|
| Tra cứu mã nguồn, dựng tư liệu, liệt kê các phương án kèm đánh đổi | **agent** (đề cho phép) |
| **Tám quyết định nghiệp vụ** — xem bảng dưới | **tôi** |
| Soạn tám quyết định đó thành văn theo khung 5 thành phần | **agent** |

Tám quyết định là của tôi, chọn trong các phương án agent bày ra:

| # | Câu | Tôi chọn | Ngày |
|---|---|---|---|
| 1 | Định dạng báo cáo | Trang in được, không thêm thư viện | 09/12 |
| 2 | Ai được tải | Chỉ thủ quỹ | 09/12 |
| 3 | Số dư đầu kỳ | Bỏ khoản chi đã hủy | 09/12 |
| 4 | Biên ngày cuối tháng | Tách thành nhiệm vụ riêng | 09/12 |
| 5 | Nợ quỹ tính từ tháng nào | Từ `joined_on` của từng người | 10/12 |
| 6 | Người đã rời CLB | Không hiện trong danh sách nợ | 10/12 |
| 7 | CSV có dòng lỗi | Xem trước rồi thủ quỹ chọn | 10/12 |
| 8 | Nạp lại cùng tệp | Chặn theo mã sinh viên | 10/12 |

> ⚠️ **ĐIỀU NGƯỜI CHẤM CẦN BIẾT, VÀ NGƯỜI HỌC CẦN TỰ QUYẾT.**
> Phần **nội dung** đặc tả (phạm vi, ràng buộc, tiêu chí hoàn thành, cách chia nhiệm vụ) do
> agent soạn từ tám quyết định trên. Nếu đề hiểu "tự viết" là **tự gõ ra chữ**, thì bài này
> **chưa đạt** yêu cầu đó, và người học cần viết lại ba bản bằng lời của mình trước khi nộp.
> Nếu đề hiểu "tự viết" là **tự quyết định nội dung**, thì đạt.
> Tôi không tự nhận thay người học. **Đọc lại ba bản, sửa cho thành lời của bạn, rồi xóa
> khối này.**

## Dùng vào việc gì

Ngoài ba bản đặc tả nói ở trên: tra cứu mã nguồn, **thực hiện NV1** trong một phiên riêng,
đọc diff, commit, và soạn toàn bộ tệp bằng chứng trong thư mục này.

## Phần tôi tự làm

- Tám quyết định nghiệp vụ ở bảng trên.
- Chọn NV1 làm nhiệm vụ giao cho phiên, và yêu cầu giao bằng **nguyên văn** đặc tả, không
  diễn giải lại — để bài kiểm tra chính bản đặc tả chứ không phải kiểm tra cách tôi nói.

## Đã kiểm chứng bằng cách nào

- **Mỗi tiêu chí trong `01-doi-chieu.md` dẫn một dòng cụ thể** trong `05-diff.txt` hoặc
  `06-ket-qua-kiem-thu.txt`, không tiêu chí nào kết luận bằng suy luận suông.
- **Đọc diff trước khi commit**, không commit thẳng: `git diff -- app` cho thấy đúng 2 dòng
  đổi; `git diff --numstat -- tests` cho thấy `54 0`, tức **0 dòng kiểm thử bị xóa**.
- **Tự chạy lại `pytest`** sau khi agent báo xong: 76 passed, khớp con số agent đưa.
- **Agent tự chạy đột biến** (hoàn nguyên `<=` về `<` → đúng 2 kiểm thử biên đỏ), nên ba
  kiểm thử mới không phải kiểm thử rỗng.
- **Lỗi trong đặc tả được ghi lại, không che**: `01-doi-chieu.md` nêu rõ tiêu chí 2 của tôi
  viết "một tháng 28 ngày" — một ví dụ cụ thể thay vì một tính chất — nên đã vô tình bỏ sót
  ca tháng 2 năm nhuận, và nêu cách sửa.
