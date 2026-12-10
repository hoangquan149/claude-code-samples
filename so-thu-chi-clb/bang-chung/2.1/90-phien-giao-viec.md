# Bản ghi phiên giao việc — NV1 bài 2.1

> Phiên chạy trong Claude Code trên desktop app nên không có `/export`. Đây là bản chép
> lại trung thực. Đã đọc lại: không có bí mật hay dữ liệu cá nhân.

## Câu giao việc đầu tiên — nguyên văn, đầy đủ

```
Làm việc trong dự án tại /Users/quannh/Workspace/claude-code-samples/so-thu-chi-clb

Đây là NV1 trong bản đặc tả "Xuất báo cáo tháng". Dưới đây là nguyên văn phần đặc tả tương ứng.

NV1 — Sửa biên ngày cuối tháng. `app/services/reports.py:33,44` lọc `received_on < end` và `spent_on < end`, trong khi `month_range` (`app/dates.py:42-45`) trả `end` là ngày cuối tháng thật. Giao dịch ghi đúng ngày cuối tháng **đang bị loại khỏi báo cáo**. Đổi sang `<= end` và thêm kiểm thử cho giao dịch ngày 31.

Ràng buộc:
- Tiền là **số nguyên VND**, không `float`. Hiển thị qua bộ lọc `vnd`.
- Câu SQL chỉ nằm trong `app/services/`; route chỉ gọi service.
- Không thêm phụ thuộc mới vào `requirements.txt`.
- 73 kiểm thử hiện có phải còn xanh; không sửa hay xóa kiểm thử nào đang có.

Tiêu chí hoàn thành:
1. Khoản thu và khoản chi ghi đúng ngày cuối tháng **có** trong báo cáo tháng đó.
2. Có kiểm thử dùng ngày cuối tháng của một tháng 31 ngày và một tháng 28 ngày.
3. Giao dịch ngày đầu tháng sau **không** lọt vào báo cáo tháng này.

Cách kiểm chứng: `pytest` — toàn bộ xanh, gồm kiểm thử mới cho tiêu chí 1–3.

Lưu ý vận hành: KHÔNG chạy git commit, KHÔNG chạy git add, KHÔNG tạo nhánh. Dùng ./.venv/bin/pytest.
```

## Agent báo lại

**Sửa `app/services/reports.py`** — 2 dòng trong `monthly_report()`:

> dòng 33: `WHERE i.received_on >= ? AND i.received_on < ?` → `<= ?`
> dòng 44: `WHERE status = ? AND spent_on >= ? AND spent_on < ?` → `<= ?`

> Không đổi gì khác: `month_range()` vốn đã trả `end` là ngày cuối tháng thật, nên chỉ cần
> đổi toán tử.

**Thêm 3 kiểm thử vào `tests/test_reports.py`**, không sửa hay xóa kiểm thử cũ nào —
tên và dữ liệu từng ca xem `01-doi-chieu.md`. **Kết quả:** `76 passed` (73 cũ + 3 mới).

## Agent tự kiểm chứng, không ai yêu cầu

> tôi tạm hoàn nguyên `<=` về `<` rồi chạy lại — đúng 2 kiểm thử biên mới thất bại, rồi khôi
> phục bản sửa. Vậy kiểm thử thật sự bắt được lỗi, không phải xanh giả.

## Năm chỗ agent thấy mơ hồ trong đặc tả

1. **Năm cho "tháng 28 ngày"** — đặc tả không nêu. Chọn 2/2026. Đề xuất thêm ca năm nhuận.
2. **Tiêu chí 3 đặt ở đâu** — gộp vào ca biên hay tách riêng. Làm cả hai.
3. **Phạm vi "biên ngày cuối tháng"** — đặc tả chỉ nêu `reports.py:33,44`. Agent rà thêm:

> `app/services/ledger.py:108` (`list_incomes` dùng `BETWEEN ? AND ?`, đã bao gồm hai đầu)
> và `app/services/members.py:52` (`count_members_in_period` dùng `<=` / `>=`). Lỗi chỉ ở
> `monthly_report`.

4. **"Giao dịch ngày đầu tháng sau"** — hiểu là cả thu lẫn chi, nên kiểm thử cả hai.
5. `unpaid_members` lọc theo `dues_month` chứ không theo `received_on` → không liên quan,
   không đụng tới.

Đánh giá năm chỗ này ở `01-doi-chieu.md`, phần cuối.
