# Đặc tả — Xuất báo cáo tháng

## Mục tiêu

Thủ quỹ gửi báo cáo thu chi hằng tháng cho ban chủ nhiệm mà không phải chụp màn hình.
Bản gửi đi phải đọc được trên giấy và có chỗ ký xác nhận.

## Giả định đã chốt

Chị Thu Hà để ngỏ ba câu; đây là quyết định của tôi, không phải suy ra từ mã nguồn:

| Câu | Chốt | Vì sao |
|---|---|---|
| Định dạng | **Trang in được** (CSS print, người dùng tự Ctrl+P) | Có chỗ ký như PDF, nhưng không phải thêm thư viện vào `requirements.txt` |
| Ai được tải | **Chỉ thủ quỹ** | Số liệu quỹ không phải thông tin công khai; các trang ghi sổ khác cũng đã chặn |
| Số dư đầu kỳ | **Bỏ khoản chi đã hủy** | Để `đầu kỳ + thu − chi = cuối kỳ` đúng về số học trong chính báo cáo |

Hệ quả phải chấp nhận: số dư cuối kỳ sẽ **lệch** với số dư ở trang Tổng quan, vì
`fund_balance` (`app/services/reports.py:16-19`) cộng cả khoản đã hủy. Chấp nhận lệch, và
báo cáo phải tự ghi chú điều đó — sửa `fund_balance` là việc khác, ngoài phạm vi.

## Phạm vi

**Làm:** thêm số dư đầu kỳ và cuối kỳ vào `monthly_report`; thêm chỗ ký và CSS print vào
trang `/reports/monthly`; chặn thành viên thường.

**Không làm:** không thêm thư viện PDF; không xuất CSV; không gửi email; không sửa
`fund_balance` hay trang Tổng quan; không đụng tới trang Chưa đóng quỹ.

## Chia thành nhiệm vụ nhỏ

Ba nhiệm vụ, làm lần lượt, mỗi nhiệm vụ một commit:

- **NV1 — Sửa biên ngày cuối tháng.** `app/services/reports.py:33,44` lọc `received_on < end`
  và `spent_on < end`, trong khi `month_range` (`app/dates.py:42-45`) trả `end` là ngày cuối
  tháng thật. Giao dịch ghi đúng ngày cuối tháng **đang bị loại khỏi báo cáo**. Đổi sang
  `<= end` và thêm kiểm thử cho giao dịch ngày 31.
- **NV2 — Số dư đầu kỳ và cuối kỳ.** Thêm hai khoá vào dict `monthly_report` trả về.
- **NV3 — Trang in được.** Chỗ ký + CSS print + chặn quyền.

NV1 tách riêng vì nó **sửa một lỗi đang có**, không phải chức năng mới. Gộp vào NV2 thì khi
số liệu đổi sẽ không biết do sửa lỗi hay do tính năng mới.

## Ràng buộc

- Tiền là **số nguyên VND**, không `float`. Hiển thị qua bộ lọc `vnd`.
- Câu SQL chỉ nằm trong `app/services/`; route chỉ gọi service.
- Kiểm quyền đặt ở route: `require_role(user, ROLE_TREASURER)`.
- Không thêm phụ thuộc mới vào `requirements.txt`.
- 73 kiểm thử hiện có phải còn xanh; không sửa hay xóa kiểm thử nào đang có.

## Tiêu chí hoàn thành

**NV1**

1. Khoản thu và khoản chi ghi đúng ngày cuối tháng **có** trong báo cáo tháng đó.
2. Có kiểm thử dùng ngày cuối tháng của một tháng 31 ngày và một tháng 28 ngày.
3. Giao dịch ngày đầu tháng sau **không** lọt vào báo cáo tháng này.

**NV2**

4. `monthly_report` trả thêm `opening_balance` và `closing_balance`, cả hai là `int`.
5. `opening_balance + total_income − total_expense == closing_balance`, đúng với mọi tháng.
6. Cả hai bỏ qua khoản chi `EXPENSE_CANCELLED`, nhất quán với `total_expense`.

**NV3**

7. Trang `/reports/monthly` hiện số dư đầu kỳ, cuối kỳ và một ô ký tên.
8. Thành viên thường mở trang này nhận **403**.
9. Khi in, trang không có thanh điều hướng và nút bấm.
10. Trang ghi rõ số dư này bỏ khoản đã hủy nên có thể lệch với trang Tổng quan.

## Cách kiểm chứng

- `pytest` — toàn bộ xanh, gồm kiểm thử mới cho tiêu chí 1–6.
- Tiêu chí 5 kiểm bằng một kiểm thử dựng tháng có cả khoản chi đã hủy.
- Tiêu chí 8 kiểm bằng `member_client` trong `conftest.py`, khẳng định `403`.
- Tiêu chí 7, 9 kiểm bằng mắt: mở `/reports/monthly?month=2026-03` với tài khoản `thuquy`,
  bấm Ctrl+P xem bản xem trước.
