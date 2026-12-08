# Phiên làm việc đầu tiên với Claude Code

> **Ghi chú về cách tạo tệp này.** Phiên dưới đây là phiên thật, chạy trên máy của
> chủ sở hữu kho, trong thư mục `so-thu-chi-clb`, bằng Claude Code CLI v2.1.205 đã
> đăng nhập tài khoản của chủ sở hữu. Phiên được chạy ở chế độ không tương tác
> (`claude -p`, câu hỏi đưa qua stdin) do trợ lý AI thao tác thay cho chủ sở hữu,
> nên không dùng được lệnh `/export` vốn chỉ có trong phiên tương tác. Nội dung
> dưới đây là toàn văn câu hỏi và câu trả lời của phiên đó, không chỉnh sửa.
> Chi tiết ai làm phần nào xem `00-khai-bao-ai.md`.

- Ngày chạy: 2026-12-08
- Thư mục làm việc: `so-thu-chi-clb`
- Công cụ: Claude Code CLI v2.1.205
- Lệnh: `cat cau-hoi.txt | claude -p`

---

## Câu hỏi

```
Trang báo cáo tháng (/reports/monthly) hiển thị những gì, và hàm monthly_report
tính tổng thu, tổng chi trong tháng như thế nào?
```

---

## Câu trả lời của agent (toàn văn)

## Trang `/reports/monthly` hiển thị gì

Route `report_monthly` (app/routes/reports.py:23-41) yêu cầu quyền treasurer, lấy tháng từ query param (mặc định tháng hiện tại), gọi `monthly_report()` rồi render template `reports/monthly.html`. Trang gồm:

- Tiêu đề tháng + link điều hướng "Tháng trước/Tháng sau"
- Khoảng ngày của tháng (first_day → last_day)
- 3 ô số liệu: Tổng thu, Tổng chi, Chênh lệch (net)
- Tóm tắt: quỹ thu từ hội phí (dues) vs ủng hộ (donations), số thành viên trong tháng, thu bình quân/thành viên, chênh lệch đã làm tròn
- Bảng chi theo nhóm (category), sắp xếp giảm dần theo số tiền
- Bảng chi tiết từng khoản thu (ngày, loại, thành viên, số tiền)
- Bảng chi tiết từng khoản chi (ngày, nhóm, nội dung, số tiền)

## Hàm `monthly_report` tính như thế nào

(app/services/reports.py:22-76)

1. **Xác định khoảng thời gian**: `month_range(year, month)` trả về `first_day`, `last_day`; dùng dạng ISO `start`/`end` làm biên lọc (`>= start AND < end`).
2. **Lấy khoản thu**: SELECT từ bảng `incomes` JOIN `members` (lấy tên thành viên), lọc theo `received_on` trong khoảng tháng.
3. **Lấy khoản chi**: SELECT từ bảng `expenses`, lọc thêm điều kiện `status = EXPENSE_ACTIVE` (chỉ tính khoản chi còn hiệu lực, bỏ qua khoản đã hủy) và `spent_on` trong khoảng tháng.
4. **Tổng thu** = `sum(i.amount for i in incomes)` — cộng dồn toàn bộ danh sách thu trong Python, không phải SQL SUM.
5. **Tổng chi** = `sum(e.amount for e in expenses)` tương tự.
6. **Tổng hội phí** (`dues_total`) = chỉ cộng các khoản thu có `kind == INCOME_DUES` (lọc trong Python từ list `incomes` đã lấy).
7. **Chênh lệch** (`net`) = `income_total - expense_total`.
8. Ngoài ra còn gộp chi theo nhóm (`by_category`), tính số thành viên trong tháng và thu bình quân/thành viên.

Điểm đáng chú ý: tổng thu/chi được tính bằng cách cộng dồn trên danh sách object Python (sau khi đã SELECT toàn bộ dòng), chứ không dùng `SUM()` trực tiếp trong SQL như hàm `total_income`/`fund_balance` ở trên — vì cần tái sử dụng cùng danh sách `incomes`/`expenses` để hiển thị chi tiết trên trang.
