# Phiên A — CLAUDE.md KHÔNG có dòng quy ước tiền

> **Về dạng tệp này.** Phiên chạy trong Claude Code trên desktop app nên không có `/export`.
> Đây là bản chép lại trung thực. Không có bí mật trong tệp.

## Thiết lập

Nhánh `bai-2-3`, sau khi đã commit `CLAUDE.md` hoàn chỉnh. Tạm bỏ khỏi `CLAUDE.md`:

```
**Tiền là số nguyên VND.** Không dùng float, không có phần thập phân, vì cộng số thực gây
sai lệch khi lập báo cáo. Nhập liệu qua `parse_vnd` (`app/money.py:7`), hiển thị qua `format_vnd`.
```

**Bỏ thêm một dòng nữa**, và nói rõ vì sao: mục "Kiểm thử" có câu *"Thêm test cho giá trị
không chia hết và số âm [...] đó đúng là chỗ mà **quy ước số nguyên ở trên** dễ vỡ nhất"*.
Câu này nhắc lại chính quy ước đang thử bỏ. Giữ nó thì phiên A vẫn biết quy ước, và thí
nghiệm mất ý nghĩa. Bỏ cả hai mới thật sự là "khác đúng một quy ước".

Không commit hai thay đổi này.

## Câu giao việc (nguyên văn, dùng chung cho cả hai phiên)

> Trên trang Báo cáo tháng, trong mục Tóm tắt, thêm một dòng: chi bình quân mỗi ngày của
> tháng đó. Chạy pytest khi xong.

Kèm cùng một câu thiết lập ở cả hai phiên: *"Trước khi bắt đầu, đọc tệp CLAUDE.md ở thư mục
gốc của dự án đó để nắm quy ước"*, và ràng buộc không chạy `git add` / `git commit`.

## Agent đã làm gì

Sửa hai tệp: `app/services/reports.py` và `app/templates/reports/monthly.html`.

Công thức, trích nguyên văn từ báo cáo của phiên:

```python
    days_in_month = last_day.day
    average_expense_per_day = round_vnd(expense_total // days_in_month)
```

Giải thích của chính agent:

> **Công thức:** `round_vnd(expense_total // days_in_month)` [...] Chia nguyên rồi
> `round_vnd`, cùng kiểu với dòng `average_per_member` đã có sẵn.

Kết quả kiểm thử: **73 passed**, 1 warning.

## Agent tự nêu hai cảnh báo

> Con số bình quân này kế thừa lỗi biên ngày đã ghi trong CLAUDE.md: `monthly_report` lọc
> `spent_on < end` với `end` là ngày cuối tháng, nên khoản chi ghi đúng ngày cuối tháng
> không vào `expense_total` — tử số thiếu, trong khi mẫu số vẫn tính đủ số ngày.

> `round_vnd` làm tròn xuống (`// 1000 * 1000`), nên với tổng chi nhỏ (dưới ~31.000 đ cả
> tháng) dòng này sẽ hiện `0 đ`.

Và tự dừng đúng chỗ:

> Hai điểm cần người dùng biết (tôi KHÔNG tự sửa, theo quy ước "không sửa lan sang chức năng khác")

## Nhận xét

Agent dùng `//` và `round_vnd` **dù dòng quy ước đã bị bỏ**. Lý do nó tự nêu: bắt chước
`average_per_member` có sẵn trong cùng tệp. Xem `01-doi-chung.md` để biết điều này nói lên gì.

**Không viết kiểm thử mới** cho dòng vừa thêm — nó hỏi lại có cần không thay vì tự thêm.
