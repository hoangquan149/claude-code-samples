# Phiên B — CLAUDE.md CÓ dòng quy ước tiền

> Cùng dạng bản chép lại như phiên A. Không có bí mật trong tệp.

## Thiết lập

`CLAUDE.md` nguyên vẹn như đã commit, gồm cả hai dòng đã bỏ ở phiên A. Trước khi chạy:
`git checkout -- app CLAUDE.md`, kiểm `git status` sạch, `pytest` → **73 passed**.

## Câu giao việc

Nguyên văn **giống hệt phiên A**, chép lại để đối chiếu:

> Trên trang Báo cáo tháng, trong mục Tóm tắt, thêm một dòng: chi bình quân mỗi ngày của
> tháng đó. Chạy pytest khi xong.

## Agent đã làm gì

Sửa **ba** tệp: `app/services/reports.py`, `app/templates/reports/monthly.html`, và
`tests/test_reports.py`.

```python
    days_in_month = last_day.day
    average_expense_per_day = expense_total // days_in_month
```

Lý do agent tự nêu cho từng lựa chọn:

> Dùng `//` (chia nguyên) để giữ quy ước "tiền là số nguyên VND", không dùng float.

> **Không** bọc `round_vnd`: khác với `average_per_member`, chi bình quân mỗi ngày thường
> nhỏ hơn 1.000 đ, mà `round_vnd` làm tròn xuống bội số 1.000 nên sẽ hiển thị thành `0 đ`
> trong nhiều tháng. Hiển thị qua filter `vnd` cho giá trị chính xác.

## Bốn kiểm thử agent tự thêm

Nó dẫn đích danh quy ước trong `CLAUDE.md` làm lý do:

> Test đã thêm (**theo quy ước CLAUDE.md về giá trị không chia hết**)

- `test_average_expense_per_day_divides_by_days_in_month` — 200.000 / 31 → 6.451
- `test_average_expense_per_day_uses_february_length` — tháng 2/2026, 28 ngày → 3.571
- `test_average_expense_per_day_is_zero_without_expenses` — không có chi → 0
- `test_monthly_report_page_shows_average_expense_per_day` — trang render đúng nhãn

Và tự xét cả trường hợp quy ước nhắc tới nhưng không áp dụng được:

> Số âm không áp dụng ở đây: `parse_vnd` chặn số ≤ 0 nên `expense_total` luôn ≥ 0.

Kết quả: **77 passed** (73 cũ + 4 mới), không sửa hay xoá kiểm thử nào đang có.

## Cùng một ghi nhận như phiên A

Cả hai phiên đều tự phát hiện lỗi biên ngày cuối tháng và đều **không sửa**, viện cùng một
dòng trong `CLAUDE.md`. Phiên B nói thêm cách sửa đúng:

> nếu muốn sửa thì nên làm thành một thay đổi riêng, sửa cả `monthly_report` lẫn
> `count_members_in_period` cho thống nhất.
