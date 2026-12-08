# CLAUDE.md

Hướng dẫn cho Claude Code khi làm việc với kho này.

## Dự án

Sổ thu chi câu lạc bộ — ứng dụng web quản lý quỹ: thành viên, khoản thu (quỹ tháng và ủng hộ), khoản chi, báo cáo tháng.

FastAPI + SQLite + Jinja2, giao diện render phía máy chủ, không có framework frontend.

## Lệnh thường dùng

```bash
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt
./.venv/bin/pytest                      # 73 test
./.venv/bin/python -m scripts.seed      # tạo dữ liệu mẫu
./.venv/bin/uvicorn app.main:app --reload
```

## Kiến trúc

Ba tầng, một chiều: `app/routes/` → `app/services/` → SQLite.

- **`app/routes/`** — tầng HTTP. Nhận request, kiểm quyền, gọi service, render template.
- **`app/services/`** — nghiệp vụ và SQL. `ledger.py` (thu chi), `members.py`, `reports.py`.
- **`app/templates/`** — Jinja2, khung chung ở `base.html`.
- **`app/`** gốc — hạ tầng: `db.py`, `auth.py`, `models.py`, `money.py`, `dates.py`, `config.py`, `templating.py`, `main.py`.

## Quy ước bắt buộc giữ

**Route không viết SQL.** Mọi `conn.execute` nằm trong `app/services/`. Hiện tại không có ngoại lệ nào — đừng tạo ngoại lệ đầu tiên.

**Tiền là số nguyên VND.** Không dùng float, không có phần thập phân. Nhập liệu đi qua `parse_vnd` (`app/money.py:7`), hiển thị qua `format_vnd`.

**Ngày lưu dạng chuỗi ISO `YYYY-MM-DD`.** So sánh ngày trong SQL là so sánh chuỗi. Tháng đóng quỹ là khoá `YYYY-MM` (`app/dates.py:32`).

**Lỗi nghiệp vụ ném `LedgerError`**, lớp này kế thừa `ValueError` (`app/services/ledger.py:18`) để route bắt thống nhất bằng một khối `except ValueError`.

**Kiểm quyền đặt ở route**, không ở service: `require_role(user, ROLE_TREASURER)`.

**Khoản chi không bị xoá**, chỉ đổi `status` sang `EXPENSE_CANCELLED`.

## Chỗ cần cẩn thận

**Biên ngày của báo cáo tháng.** `monthly_report` (`app/services/reports.py:24-25`) lấy `end` là **ngày cuối tháng** rồi lọc `< end`, nên giao dịch ghi đúng ngày cuối tháng bị loại khỏi báo cáo. Cùng giá trị `end` đó lại được truyền cho `count_members_in_period`, nơi dùng `<=` (bao gồm). Hai chuẩn biên khác nhau trong một hàm. Sửa chỗ này phải sửa cả hai nơi và thêm test cho ngày cuối tháng.

**`round_vnd` làm tròn xuống, không phải gần nhất.** `app/money.py:43` dùng `amount // 1000 * 1000`. Với số âm kết quả xa 0 hơn: `round_vnd(-1500)` ra `-2000`. Docstring dòng 39 nói "nearest thousand" — mô tả sai hành vi. Hàm này áp lên chênh lệch thu chi, vốn có thể âm.

**`fund_balance` không lọc trạng thái.** `app/services/reports.py:18` cộng mọi khoản chi kể cả đã huỷ, khác với `monthly_report` vốn lọc `EXPENSE_ACTIVE`.

**`category` không được đối chiếu với `EXPENSE_CATEGORIES`.** `app/services/ledger.py:145` chỉ mặc định `"Khác"` khi rỗng.

## Kiểm thử

`tests/` song song cấu trúc `app/`, fixture dùng chung ở `conftest.py`. Sửa logic nghiệp vụ thì thêm test vào tệp tương ứng. Lưu ý: 73 test hiện tại đều xanh nhưng không bao phủ biên ngày cuối tháng cũng như `round_vnd` với số âm.

## Không được làm

- Không commit `.env` (đã có trong `.gitignore`, chỉ commit `.env.example`).
- Không đưa dữ liệu thật vào kho: đây là kho mẫu dạy học, tài khoản demo để lộ mật khẩu trong `app/auth.py:38-41` là cố ý.
