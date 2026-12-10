# Kế hoạch đầu tiên của agent — NV1 `unpaid_summary`

> Nguyên văn bản kế hoạch agent đưa ra ở phiên lập kế hoạch, **trước khi** có phản hồi nào.
> Chưa sửa tệp nào; agent chỉ đọc mã nguồn.

## 1. Hiện trạng đã khảo sát

- `app/services/reports.py` — chứa `unpaid_members` (dòng 79–93) với đúng hai lỗ hổng đặc tả nêu: không lọc `status`, không xét `joined_on`. Cũng là nơi đặt `monthly_report`, `dashboard_summary`.
- `app/dates.py` — có `parse_month`, `month_key`, `next_month`, `month_range`; **chưa có** hàm sinh dãy tháng giữa hai mốc. Đây là mảnh còn thiếu duy nhất về logic tháng.
- `app/models.py` — `MEMBER_ACTIVE = "active"`, `MEMBER_LEFT = "left"`, `INCOME_DUES = "dues"`, dataclass `Member` (có `joined_on`, `status`).
- `app/schema.sql` — `incomes.dues_month TEXT` (khóa `YYYY-MM`), `members.joined_on TEXT` (ISO `YYYY-MM-DD`), đã có index trên `dues_month`.
- `app/services/ledger.py` chặn trùng (`kind`,`member_id`,`dues_month`) ⇒ mỗi người mỗi tháng tối đa **một** dòng quỹ.
- Mẫu lớp lỗi đang dùng: `MemberError(ValueError)`, `LedgerError(ValueError)`. `reports.py` **chưa** có lớp lỗi riêng.
- `tests/conftest.py` đã có sẵn fixture đủ dùng: `conn`, `make_member`, `pay_dues`, `treasurer_client`, `member_client`.
- Tiêu chí 9 **hiện đang đạt**: `grep -rn "conn.execute" app/routes/` không có kết quả.

## 2. Những giả định tôi đang dựa vào (cần người thực thi xác nhận hoặc chấp nhận)

1. **Không sửa `unpaid_members`.** Đặc tả nói "làm trang mới", nên logic đúng nằm trong hàm mới. Hệ quả cần nói rõ: `dashboard_summary["unpaid_count"]` vẫn đếm cả người đã rời CLB — một điểm không nhất quán còn lại, nên ghi vào `docs/issues/` hoặc để NV sau, không lặng lẽ sửa trong NV1.
2. **"Đã đóng" là có tồn tại dòng `incomes` với `kind='dues'` cho tháng đó, bất kể số tiền.** Người đóng thiếu (ví dụ 20.000) vẫn tính là đã đóng tháng đó. Đây là cách duy nhất khớp tiêu chí 4 (`tổng == số tháng × 50.000`); nếu muốn tính thiếu theo số tiền thì tiêu chí 4 sai.
3. **Tháng gia nhập = `joined_on[:7]`** (cắt chuỗi), nên người vào ngày 20 vẫn nợ cả tháng đó — thỏa tiêu chí 3.
4. **`upto_month` không bị chặn ở tháng hiện tại.** Hàm chỉ kiểm định dạng; route ở NV2 sẽ mặc định `current_month_key()`.
5. **Sắp xếp tên dùng so sánh chuỗi Python mặc định** (dấu tiếng Việt xếp sau chữ không dấu) — giống `ORDER BY full_name` của SQLite hiện tại.
6. Kiểm thử dùng ngày cố định năm 2026 như các kiểm thử sẵn có; mọi ngày trong kiểm thử mới phải ≤ hôm nay.

## 3. Thiết kế

### 3.1 Helper tháng — `app/dates.py`

```python
def month_keys_between(start_month: str, end_month: str) -> list[str]:
    """Mọi khóa tháng từ start_month đến end_month, bao gồm hai đầu.
    Trả về danh sách rỗng nếu start_month > end_month."""
```

Đặt ở `app/dates.py` chứ không để private trong `reports.py`: đây chính là "logic khoảng tháng" mà đặc tả nói là phần dễ sai, tách ra thì kiểm bằng `pytest` thuần, không cần CSDL; NV2/NV3 cũng dùng lại được.

### 3.2 Lớp lỗi — `app/services/reports.py`

```python
class ReportError(ValueError):
    """Raised when a report cannot be produced from the given arguments."""
```

### 3.3 Hàm chính — `unpaid_summary(conn, upto_month: str) -> list[dict]`

1. `parse_month(upto_month)` trong `try`, bắt `ValueError` → `raise ReportError(...) from exc`; chuẩn hóa `2026-3` → `2026-03`.
2. **Truy vấn 1** — thành viên đang sinh hoạt:
   `SELECT * FROM members WHERE status = ? AND substr(joined_on, 1, 7) <= ? ORDER BY full_name`
3. **Truy vấn 2** — các tháng đã đóng, một lần cho tất cả (tránh N+1), gom thành `dict[int, set[str]]`.
4. Mỗi thành viên: `expected = month_keys_between(member.joined_on[:7], upto)`; `missing = [m for m in expected if m not in paid.get(member.id, ())]` — xử lý đúng trường hợp đóng cách quãng.
5. Bỏ qua ai có `missing` rỗng (tiêu chí 5).
6. Mỗi dòng: `{"member", "months", "months_count", "total_due"}`; `total_due = len(missing) * MONTHLY_DUES`, phép nhân số nguyên (tiêu chí 4).
7. Sắp xếp `(-total_due, full_name)` (tiêu chí 6).

**Vì sao hai truy vấn + tính trong Python, không phải một câu SQL:** sinh dãy tháng trong SQLite phải dùng recursive CTE, rất khó đọc và khó kiểm.

**Lựa chọn thay thế:** một dataclass `UnpaidRow` thay cho `dict`. Chọn `dict` vì đồng nhất với `monthly_report` trong cùng tệp. Nếu NV3 cần gắn thêm hành vi thì lúc đó chuyển sang dataclass hợp lý hơn — nêu rõ để NV3 cân nhắc, đừng đổi ngầm.

## 4. Các bước thực hiện

1. `app/dates.py`: thêm `month_keys_between`.
2. `tests/test_dates.py`: **thêm** kiểm thử cho helper (khoảng một tháng, bắc qua năm `2025-11`→`2026-02`, `start > end` trả rỗng, định dạng sai ném `ValueError`).
3. `app/services/reports.py`: thêm `ReportError` và `unpaid_summary`. Không chạm `unpaid_members`, `dashboard_summary`.
4. `tests/test_unpaid_summary.py` (tệp mới): kiểm thử tiêu chí 1–6.

## 5. Kiểm thử — ánh xạ từng tiêu chí

| Tiêu chí | Kiểm thử |
|---|---|
| 1 | 2 người, một người `mark_left` → không có trong kết quả |
| 2, 3 | `joined_on="2026-03-20"`, `upto="2026-05"` → `months == ["2026-03","2026-04","2026-05"]` |
| 4 | nợ 3 tháng → `total_due == 150_000` và là `int` |
| 5 | đóng đủ mọi tháng → không xuất hiện |
| 6 | ba người nợ 3/3/2 tháng, tên `A…` và `B…` → đúng dãy tên |

Thêm ngoài danh sách bắt buộc: đóng cách quãng; `joined_on` sau `upto_month`; định dạng sai ném `ReportError`; `"2026-3"` được chuẩn hóa; đóng số tiền khác 50.000 vẫn tính là đã đóng.

## 6. Cách kiểm chứng

```bash
.venv/bin/python -m pytest
grep -rn "conn.execute" app/routes/               # tiêu chí 9: không có kết quả
```

## 7. Rủi ro và điểm cần chú ý

- **Dữ liệu seed không bộc lộ được tiêu chí 2–3:** `scripts/seed.py` cho mọi thành viên cùng `joined_on`. Logic `joined_on` **chỉ** được chứng minh bằng `pytest`, không nhìn thấy qua giao diện ở NV2.
- **Kiểm thử cột mốc 2026 sẽ mục theo thời gian.**
- **Đừng đổi chữ ký `unpaid_members`:** `app/routes/reports.py` và `dashboard_summary` đang gọi nó.
