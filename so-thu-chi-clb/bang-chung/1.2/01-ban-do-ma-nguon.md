# Bản đồ mã nguồn — Sổ thu chi câu lạc bộ

Ứng dụng FastAPI + SQLite + Jinja2. Kiến trúc ba tầng: `routes` → `services` → `db`.

## 1. Thư mục chính và vai trò

| Thư mục | Vai trò |
|---|---|
| `app/routes/` | Tầng HTTP. Mỗi tệp một nhóm URL: `expenses.py`, `incomes.py`, `reports.py`, `members.py`, `auth.py`, `home.py`. Nhận request, kiểm quyền, gọi service, render template. Không viết SQL. |
| `app/services/` | Tầng nghiệp vụ. `ledger.py` (193 dòng, thu chi), `members.py` (126), `reports.py` (107). Chứa validate và truy vấn SQL. Không biết gì về HTTP. |
| `app/templates/` | Giao diện Jinja2, chia thư mục con theo nhóm chức năng, khung chung ở `base.html`. |
| `app/` (gốc) | Hạ tầng dùng chung: `db.py` (kết nối SQLite), `auth.py` (phiên, phân quyền), `models.py` (dataclass ánh xạ dòng), `money.py`, `dates.py`, `config.py`, `templating.py`, `main.py` (khởi tạo app). |
| `app/schema.sql` | Định nghĩa bảng SQLite. |
| `app/static/` | CSS tĩnh. |
| `tests/` | 8 tệp test song song cấu trúc `app/`, fixture ở `conftest.py`. |
| `scripts/` | `seed.py` tạo dữ liệu mẫu. |
| `docs/` | Ghi chú issue và ý tưởng, không phải mã chạy. |

## 2. Luồng xử lý

### 2.1. Thêm một khoản chi

**Bước 1** — `app/routes/expenses.py:51-57`, nhận form qua `POST /expenses/new`:

```python
@router.post("/new")
def new_expense(
    request: Request,
    spent_on: str = Form(""),
    amount: str = Form(""),
    category: str = Form(""),
    description: str = Form(""),
```

**Bước 2** — kiểm quyền thủ quỹ, `app/routes/expenses.py:61`:

```python
    require_role(user, ROLE_TREASURER)
```

**Bước 3** — đổi chuỗi tiền thành số nguyên, `app/routes/expenses.py:66`:

```python
            amount=parse_vnd(amount),
```

**Bước 4** — gọi service, `app/routes/expenses.py:63`:

```python
        expense = create_expense(
```

**Bước 5** — validate trong service, `app/services/ledger.py:139-145`:

```python
    if not isinstance(amount, int) or amount <= 0:
        raise LedgerError("Số tiền phải là số nguyên dương.")
    spent = _check_entry_date(spent_on)
    description = description.strip()
    if not description:
        raise LedgerError("Hãy ghi nội dung khoản chi.")
    category = category.strip() or "Khác"
```

**Bước 6** — chặn ngày tương lai, `app/services/ledger.py:27-28`:

```python
    if d > today():
        raise LedgerError("Không ghi sổ cho ngày ở tương lai.")
```

**Bước 7** — ghi database, `app/services/ledger.py:147-154`:

```python
    cur = conn.execute(
        """
        INSERT INTO expenses (spent_on, amount, category, description, status, created_by)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (spent, amount, category, description, EXPENSE_ACTIVE, created_by),
    )
    conn.commit()
```

**Bước 8** — kết thúc, `app/routes/expenses.py:80-81` (thành công) hoặc `71-79` (lỗi, render lại form với HTTP 400):

```python
    flash(request, f"Đã ghi khoản chi: {expense.description}.")
    return RedirectResponse("/expenses", status_code=303)
```

### 2.2. Xem báo cáo tháng

**Bước 1** — `app/routes/reports.py:23-26`, `GET /reports/monthly`:

```python
@router.get("/monthly")
def report_monthly(
    request: Request,
    month: str = "",
```

**Bước 2** — kiểm quyền, `app/routes/reports.py:30`:

```python
    require_role(user, ROLE_TREASURER)
```

**Bước 3** — xác định tháng, mặc định tháng hiện tại, `app/routes/reports.py:17`:

```python
        return parse_month(month or current_month_key())
```

**Bước 4** — gọi service, `app/routes/reports.py:35`:

```python
    report = monthly_report(conn, year, mon)
```

**Bước 5** — tính biên ngày, `app/services/reports.py:24-25`:

```python
    first_day, last_day = month_range(year, month)
    start, end = first_day.isoformat(), last_day.isoformat()
```

**Bước 6** — truy vấn khoản thu, `app/services/reports.py:33`:

```python
            WHERE i.received_on >= ? AND i.received_on < ?
```

và khoản chi, `app/services/reports.py:44` — có thêm điều kiện trạng thái:

```python
            WHERE status = ? AND spent_on >= ? AND spent_on < ?
```

**Bước 7** — tổng hợp trong Python, `app/services/reports.py:51-53`:

```python
    income_total = sum(i.amount for i in incomes)
    expense_total = sum(e.amount for e in expenses)
    dues_total = sum(i.amount for i in incomes if i.kind == INCOME_DUES)
```

**Bước 8** — render, `app/routes/reports.py:41`:

```python
    return render(request, "reports/monthly.html", context, user=user)
```

Template `app/templates/reports/monthly.html` hiển thị 3 ô số liệu (dòng 13-17), tóm tắt (19-27), bảng chi theo nhóm (29-41) và hai bảng chi tiết (43-69).

## 3. Quy ước phát hiện được

| Quy ước | Bằng chứng |
|---|---|
| Mọi số tiền là **số nguyên VND**, không có phần thập phân. | `app/money.py:3`, `parse_vnd` từ chối dấu phẩy (dòng 16-17) |
| Ngày lưu trong database dưới dạng **chuỗi ISO** `YYYY-MM-DD`, so sánh bằng so sánh chuỗi. | `app/dates.py:1`, truy vấn ở `app/services/reports.py:33` |
| Tháng đóng quỹ là **khoá chuỗi** `YYYY-MM`. | `app/dates.py:32-34` |
| Lỗi nghiệp vụ ném dưới dạng `ValueError` để route bắt thống nhất bằng một khối `except`. | `app/services/ledger.py:18`, `app/routes/expenses.py:71` |
| Kiểm quyền đặt ở **route**, không ở service. | `app/routes/expenses.py:41, 61, 92`; `app/routes/reports.py:30, 51` |
| Khoản chi không bị xoá, chỉ đổi trạng thái sang huỷ. | `app/models.py` (`EXPENSE_ACTIVE`, `EXPENSE_CANCELLED`), lọc ở `app/services/reports.py:44` |
| Route không viết SQL; mọi truy vấn nằm trong service. | Không có `conn.execute` nào trong `app/routes/` |

## 4. Điều còn chưa rõ

1. **Biên ngày cuối tháng.** `app/services/reports.py:33` dùng `< end` với `end` là ngày cuối tháng, nên giao dịch ghi đúng ngày đó không vào báo cáo. Chưa rõ cố ý hay nhầm. Kiểm chứng ở `02-kiem-chung-agent.md`, mục 3.

2. **Hai chuẩn biên trong cùng một hàm.** Cùng giá trị `end`, giao dịch dùng `<` (loại trừ) còn `count_members_in_period` dùng `<=` (bao gồm). Xem mục 4 của tệp 02.

3. **Docstring `round_vnd` mô tả sai hàm của chính nó** — nói "nearest thousand" nhưng thực tế làm tròn xuống. Xem mục 1 của tệp 02.

4. **`fund_balance` không lọc trạng thái.** `app/services/reports.py:18` cộng mọi khoản chi kể cả đã huỷ, trong khi `monthly_report:44` có lọc `EXPENSE_ACTIVE`. Chưa rõ vì sao khác nhau.

5. **`category` không được kiểm với danh sách cho sẵn.** `app/services/ledger.py:145` chỉ mặc định `"Khác"` nếu rỗng, không đối chiếu `EXPENSE_CATEGORIES` mà route truyền xuống template. Chưa rõ có chặn ở đâu khác không.
