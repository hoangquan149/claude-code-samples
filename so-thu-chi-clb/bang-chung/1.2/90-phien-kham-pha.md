# Phiên khám phá mã nguồn

> **Ghi chú về cách tạo tệp này.** Phiên dưới đây là phiên thật, chạy trên máy của
> chủ sở hữu kho, trong thư mục `so-thu-chi-clb`, bằng Claude Code CLI v2.1.205 đã
> đăng nhập tài khoản của chủ sở hữu. Phiên chạy ở chế độ không tương tác
> (`claude -p`, câu hỏi đưa qua stdin) do trợ lý AI thao tác thay cho chủ sở hữu,
> nên không dùng được lệnh `/export` vốn chỉ có trong phiên tương tác. Nội dung
> dưới đây là toàn văn câu hỏi và câu trả lời, không chỉnh sửa.
> Chi tiết ai làm phần nào xem `00-khai-bao-ai.md`.

- Ngày chạy: 2026-12-08
- Thư mục làm việc: `so-thu-chi-clb`
- Công cụ: Claude Code CLI v2.1.205

---

## Câu hỏi

```
Tôi đang lập bản đồ mã nguồn cho dự án này. Trả lời ba câu, mỗi nhận định đều dẫn
tệp và số dòng:

1. Các thư mục chính của dự án và vai trò từng thư mục.
2. Luồng xử lý khi người dùng thêm một khoản chi: các bước theo thứ tự, từ route
   tới khi ghi vào database.
3. Hàm round_vnd trong app/money.py làm tròn như thế nào? Nó xử lý số âm ra sao?
```

---

## Câu trả lời của agent (toàn văn)

## 1. Thư mục chính

- **`app/routes/`** – tầng HTTP: định nghĩa các `APIRouter` cho từng nghiệp vụ (`expenses.py`, `incomes.py`, `members.py`, `reports.py`, `auth.py`, `home.py`). Nhận request, gọi service, trả về template/redirect.
- **`app/services/`** – tầng nghiệp vụ/ghi sổ: `ledger.py` (thu/chi), `members.py` (thành viên), `reports.py` (báo cáo tổng hợp). Đây là nơi chứa logic validate và truy vấn SQL.
- **`app/templates/`** – giao diện Jinja2, chia theo domain (`expenses/`, `incomes/`, `members/`, `reports/`).
- **`app/` (gốc)** – hạ tầng dùng chung: `db.py` (kết nối SQLite), `models.py` (dataclass ánh xạ row), `money.py` (xử lý số tiền VND), `dates.py` (ngày tháng), `auth.py` (phân quyền), `config.py`, `main.py` (khởi tạo FastAPI app), `templating.py`.
- **`app/schema.sql`** – định nghĩa bảng SQLite.
- **`app/static/`** – CSS tĩnh.
- **`scripts/`** – `seed.py` để tạo dữ liệu mẫu.
- **`tests/`** – test theo từng module, song song với cấu trúc `app/`.
- **`docs/`** – ghi chú issue/ý tưởng, không phải code chạy.
- **`bang-chung/`** – thư mục bằng chứng/báo cáo riêng (không phải mã nguồn ứng dụng).

## 2. Luồng thêm một khoản chi

1. `app/routes/expenses.py:51` – `POST /expenses/new` nhận form (`spent_on`, `amount`, `category`, `description`).
2. `app/routes/expenses.py:61` – `require_role(user, ROLE_TREASURER)` kiểm tra quyền thủ quỹ.
3. `app/routes/expenses.py:66` – `parse_vnd(amount)` (định nghĩa tại `app/money.py:7`) chuyển chuỗi nhập tay thành `int` VND, raise `ValueError` nếu sai định dạng/âm/0.
4. `app/routes/expenses.py:63` gọi `create_expense(...)` tại `app/services/ledger.py:130`.
5. Trong `create_expense`:
   - `app/services/ledger.py:139` kiểm tra `amount` là int dương.
   - `app/services/ledger.py:141` gọi `_check_entry_date` (`app/services/ledger.py:22`) để parse ngày và chặn ngày tương lai.
   - `app/services/ledger.py:142-145` chuẩn hóa `description` (bắt buộc) và `category` (mặc định "Khác").
   - `app/services/ledger.py:147-153` thực thi `INSERT INTO expenses ...` qua `conn.execute`, trạng thái mặc định `EXPENSE_ACTIVE`.
   - `app/services/ledger.py:154` `conn.commit()` ghi xuống database (SQLite, kết nối lấy từ dependency `get_db` tại `app/db.py:35`).
   - `app/services/ledger.py:155` đọc lại bản ghi vừa tạo bằng `get_expense` (`app/services/ledger.py:158`) và trả về đối tượng `Expense`.
6. Về lại route: nếu `ValueError`/`LedgerError` được raise, `app/routes/expenses.py:71-79` render lại form kèm lỗi (HTTP 400). Nếu thành công, `app/routes/expenses.py:80-81` flash thông báo rồi `RedirectResponse("/expenses", status_code=303)`.

## 3. `round_vnd` (`app/money.py:38`)

```python
return amount // 1000 * 1000
```

- Làm tròn **xuống** theo bội số 1000 gần nhất bằng phép chia nguyên (floor division), không phải làm tròn đến giá trị gần nhất (không có "làm tròn lên" khi phần dư ≥ 500).
- Với số âm: `//` trong Python làm tròn về phía âm vô cực, nên kết quả lại *xa 0 hơn* (giá trị âm hơn), không phải cắt về phía 0. Ví dụ: `round_vnd(-500)` → `-500 // 1000 * 1000` = `-1 * 1000` = `-1000` (không phải `0`); `round_vnd(-1500)` → `-2000` (không phải `-1000`). Đây là hành vi bất đối xứng so với số dương (ví dụ `round_vnd(1500)` = `1000`), nên nếu dùng cho số âm cần lưu ý kỹ.
