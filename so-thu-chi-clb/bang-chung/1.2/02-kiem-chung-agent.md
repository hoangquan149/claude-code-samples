# Kiểm chứng nhận định của agent

Phiên khám phá: `90-phien-kham-pha.md`, ngày 2026-12-08.

## Kết luận chung

**Không tìm thấy chỗ agent giải thích sai.** Năm nhận định dưới đây đều được tự kiểm
bằng cách mở tệp và chạy mã của chính dự án; cả năm đều khớp với mã nguồn.

Đáng chú ý: ở nhận định 1, agent còn **mâu thuẫn với docstring và đúng hơn docstring**.
Docstring mới là chỗ sai, không phải agent.

---

## 1. `round_vnd` làm tròn xuống, bất đối xứng với số âm

**Agent nói** (`90-phien-kham-pha.md`, mục 3):

> Làm tròn **xuống** theo bội số 1000 gần nhất bằng phép chia nguyên (floor division),
> không phải làm tròn đến giá trị gần nhất [...] Với số âm: `//` trong Python làm tròn
> về phía âm vô cực, nên kết quả lại *xa 0 hơn*

**Mã nguồn** — `app/money.py:38-43`:

```python
def round_vnd(amount: int) -> int:
    """Round an amount to the nearest thousand dong.

    Used for figures shown in summaries, where exact dong are just noise.
    """
    return amount // 1000 * 1000
```

**Chạy thử:**

```
   round_vnd(  1999) =   1000
   round_vnd(  1500) =   1000
   round_vnd(  1000) =   1000
   round_vnd(  -500) =  -1000
   round_vnd( -1500) =  -2000
```

**Kết quả: agent đúng.** Và docstring dòng 39 nói *"nearest thousand"* — tức là làm tròn
tới nghìn **gần nhất** — trong khi `1500` cho ra `1000` chứ không phải `2000`, còn `-500`
cho ra `-1000` chứ không phải `0`. Docstring mô tả sai hành vi của chính hàm nó.

Ảnh hưởng: `round_vnd` dùng ở `app/services/reports.py:60` cho `average_per_member`, và
template `app/templates/reports/monthly.html:25` áp filter `vnd_rounded` lên **chênh lệch
thu chi** — con số có thể âm. Thâm hụt 1.500đ sẽ hiển thị thành 2.000đ.

## 2. `_check_entry_date` chặn ngày tương lai, nhưng cho phép hôm nay

**Agent nói** (mục 2, bước 5):

> gọi `_check_entry_date` (`app/services/ledger.py:22`) để parse ngày và chặn ngày tương lai

**Mã nguồn** — `app/services/ledger.py:27-28`:

```python
    if d > today():
        raise LedgerError("Không ghi sổ cho ngày ở tương lai.")
```

**Chạy thử:**

```
   hom nay      -> 2026-12-08
   ngay mai     -> LedgerError: Không ghi sổ cho ngày ở tương lai.
```

**Kết quả: agent đúng.** Toán tử là `>` chứ không phải `>=`, nên ghi sổ cho đúng ngày hôm
nay vẫn hợp lệ — đúng như mong đợi với một ứng dụng sổ sách.

## 3. Biên lọc tháng loại trừ ngày cuối tháng

**Mã nguồn** — `app/services/reports.py:24-25` và dòng 33:

```python
    first_day, last_day = month_range(year, month)
    start, end = first_day.isoformat(), last_day.isoformat()
```

```python
            WHERE i.received_on >= ? AND i.received_on < ?
```

**Chạy thử:**

```
   month_range(2026,1) = ('2026-01-01', '2026-01-31')
   giao dich 2026-01-30 -> tinh
   giao dich 2026-01-31 -> BI LOAI
```

**Kết quả: khớp mã nguồn.** `end` là ngày cuối tháng và toán tử là `<`, nên giao dịch ghi
đúng ngày cuối tháng không vào báo cáo. Agent không nêu điểm này — không sai, nhưng là chỗ
đáng ghi vào mục "Điều còn chưa rõ" của bản đồ.

## 4. Cùng một giá trị `end`, hai chuẩn biên khác nhau

**Mã nguồn** — `app/services/reports.py:59` truyền `end` cho hàm đếm thành viên:

```python
    members_in_month = count_members_in_period(conn, start, end)
```

`app/services/members.py:51-52`:

```sql
        SELECT COUNT(*) AS n FROM members
        WHERE joined_on <= ? AND (left_on IS NULL OR left_on >= ?)
```

**Kết quả: khớp mã nguồn.** Tham số tên `last_day`, điều kiện `<=` — biên **bao gồm**.
Vậy cùng chuỗi `"2026-01-31"`: giao dịch ngày đó bị loại (nhận định 3), còn thành viên gia
nhập ngày đó được tính. Hai chuẩn trong cùng một hàm, không được ghi ở đâu.

## 5. `LedgerError` kế thừa `ValueError`

**Mã nguồn** — `app/services/ledger.py:18-19`:

```python
class LedgerError(ValueError):
    """Raised when an income or expense cannot be recorded or changed."""
```

**Chạy thử:**

```
   issubclass(LedgerError, ValueError) = True
```

**Kết quả: khớp mã nguồn.** Nhờ vậy khối `except ValueError` duy nhất ở
`app/routes/expenses.py:71` bắt được cả lỗi định dạng tiền từ `parse_vnd` lẫn lỗi nghiệp vụ
từ `create_expense`. Đây là quy ước ngầm: service ném lỗi nghiệp vụ dưới dạng `ValueError`
để tầng route xử lý thống nhất.
