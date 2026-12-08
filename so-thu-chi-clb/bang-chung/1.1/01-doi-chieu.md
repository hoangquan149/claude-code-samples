# Đối chiếu nhận định của agent với mã nguồn

## 1. Nhận định của agent (trích nguyên văn)

Về trang `/reports/monthly`, agent nói:

> **Lấy khoản thu**: SELECT từ bảng `incomes` JOIN `members` (lấy tên thành viên), lọc theo `received_on` trong khoảng tháng.

Và mô tả cách xác định khoảng thời gian:

> **Xác định khoảng thời gian**: `month_range(year, month)` trả về `first_day`, `last_day`; dùng dạng ISO `start`/`end` làm biên lọc (`>= start AND < end`).

Agent cũng mở đầu phần giải thích bằng câu:

> ## Hàm `monthly_report` tính như thế nào

Nguồn: phiên Claude Code ngày 2026-12-08, toàn văn ở `90-phien-dau-tien.md`.

## 2. Tệp và số dòng đã mở để đối chiếu

- `app/services/reports.py`, dòng 22–26 và 29–37 — hàm `monthly_report`
- `app/dates.py`, dòng 42–45 — hàm `month_range`
- `app/templates/reports/monthly.html`, dòng 13–26 — phần hiển thị số liệu

## 3. Mã nguồn nguyên văn

`app/services/reports.py`, dòng 22–26:

```python
def monthly_report(conn: sqlite3.Connection, year: int, month: int) -> dict:
    """Income and expense figures for one calendar month."""
    first_day, last_day = month_range(year, month)
    start, end = first_day.isoformat(), last_day.isoformat()
```

`app/services/reports.py`, dòng 29–37:

```python
        for row in conn.execute(
            """
            SELECT i.*, m.full_name AS member_name
            FROM incomes i LEFT JOIN members m ON m.id = i.member_id
            WHERE i.received_on >= ? AND i.received_on < ?
            ORDER BY i.received_on, i.id
            """,
            (start, end),
        )
```

`app/dates.py`, dòng 42–45:

```python
def month_range(year: int, month: int) -> tuple[date, date]:
    """Return the first and the last day of a month."""
    last = calendar.monthrange(year, month)[1]
    return date(year, month, 1), date(year, month, last)
```

## 4. Kết luận

**Agent mô tả đúng về mặt cơ chế, nhưng sai ở kết luận quan trọng nhất.**

### Phần đúng

Mọi chi tiết agent nêu đều khớp với mã nguồn khi đối chiếu từng dòng:

- Trang yêu cầu quyền treasurer, lấy tháng từ query param — đúng (`app/routes/reports.py`, dòng 30–31).
- Khoản chi có lọc thêm `status = EXPENSE_ACTIVE` — đúng (dòng 44).
- Tổng thu/chi cộng dồn trong Python bằng `sum(...)` chứ không dùng `SUM()` của SQL — đúng (dòng 51–52).
- Mô tả bố cục trang (3 ô số liệu, bảng chi theo nhóm, hai bảng chi tiết) — khớp với template, dòng 13–26.
- Agent **trích đúng** biên lọc là `>= start AND < end`.

### Phần sai

Agent trích đúng toán tử `<` nhưng vẫn kết luận câu truy vấn "lọc theo `received_on` **trong khoảng tháng**", và mô tả hàm như thể nó tính đủ một tháng. Đối chiếu với `month_range` thì không phải vậy.

`month_range` trả về ngày **cuối tháng**, nên với tháng 1/2026:

```
start = "2026-01-01"
end   = "2026-01-31"
```

Biên lọc là `received_on < end`, tức `< "2026-01-31"`. Khoản thu ghi đúng ngày **31/01 bị loại khỏi báo cáo tháng 1**. Muốn phủ hết tháng thì phải là `<= end`, hoặc `end` phải là ngày đầu tháng sau.

Kiểm chứng trực tiếp bằng chính hàm của ứng dụng:

```
$ python -c "from app.dates import month_range; ..."

month_range(2026,1) = ('2026-01-01', '2026-01-31')

  khoan thu ngay 2026-01-01 -> CO tinh
  khoan thu ngay 2026-01-30 -> CO tinh
  khoan thu ngay 2026-01-31 -> BI BO SOT
```

### Vì sao kết luận như vậy

Docstring của hàm ghi *"Income and expense figures for one calendar month"*, còn agent diễn đạt lại thành "trong khoảng tháng". Cả hai đều mô tả ý định của hàm, không phải hành vi thật của nó. Mã nguồn lặng lẽ bỏ ngày cuối tháng, và `pytest` chạy ra **73 passed** — không test nào bắt được, nên không có gì cảnh báo người đọc.

Đây đúng là kiểu sai nguy hiểm của agent: nó không bịa ra dòng mã không tồn tại, nó trích đúng nguyên văn `>= start AND < end`, rồi gói lại thành một câu tóm tắt nghe hợp lý. Người đọc lướt qua sẽ tin ngay vì phần trích dẫn chính xác. Chỉ khi mở `month_range` ra xem `end` thật sự là ngày nào mới thấy vấn đề — tức là phải đọc thêm một tệp nữa mà agent không nhắc tới.

**Bài học rút ra:** agent trích dẫn đúng không có nghĩa là kết luận của nó đúng. Phải tự lần theo từng giá trị tới tận nơi nó được tạo ra.
