# CLAUDE.md

Hướng dẫn cho Claude Code khi làm việc với kho này.

Mỗi dòng dưới đây là điều không suy ra được từ mã nguồn. Những gì đọc code là biết
(ngôn ngữ, framework, tệp nào nằm ở đâu) đã được lược bỏ có chủ ý.

## Lệnh thường dùng

```bash
./.venv/bin/pytest                      # toàn bộ test
./.venv/bin/python -m scripts.seed      # dữ liệu mẫu; thêm --reset để xoá rồi nạp lại
./.venv/bin/uvicorn app.main:app --reload
```

Tài khoản thử: `thuquy`/`thuquy123` (thủ quỹ, ghi thu chi), `thanhvien`/`thanhvien123` (chỉ xem).

## Quy ước bắt buộc giữ

**Route không viết SQL.** Mọi `conn.execute` nằm trong `app/services/`. Hiện không có ngoại lệ nào — đừng tạo ngoại lệ đầu tiên. Phụ thuộc một chiều: `routes` → `services` → SQLite.

**Tiền là số nguyên VND.** Không dùng float, không có phần thập phân, vì cộng số thực gây sai lệch khi lập báo cáo. Nhập liệu qua `parse_vnd` (`app/money.py:7`), hiển thị qua `format_vnd`.

**Ngày lưu dạng chuỗi ISO `YYYY-MM-DD`**, so sánh trong SQL là so sánh chuỗi. Tháng đóng quỹ là khoá `YYYY-MM` (`app/dates.py:32`).

**Lỗi nghiệp vụ ném `LedgerError`** (`app/services/ledger.py:18`) hoặc `MemberError` (`app/services/members.py:12`); cả hai kế thừa `ValueError` để route bắt thống nhất bằng một khối `except ValueError`.

**Kiểm quyền đặt ở route**, không ở service: `require_role(user, ROLE_TREASURER)`.

**Không xoá bản ghi.** Khoản chi đổi `status` sang `EXPENSE_CANCELLED`; thành viên rời câu lạc bộ đổi sang `MEMBER_LEFT` và ghi `left_on`.

## Chỗ cần cẩn thận

**Biên ngày của báo cáo tháng không nhất quán.** `monthly_report` (`app/services/reports.py:25,33,44`) lấy `end` là **ngày cuối tháng** rồi lọc `< end`, nên giao dịch ghi đúng ngày cuối tháng bị loại khỏi báo cáo. Cùng giá trị `end` đó truyền cho `count_members_in_period` (`app/services/members.py:51`), nơi dùng `<=` — biên bao gồm. Hai chuẩn trong một hàm. Sửa phải sửa cả hai nơi và thêm test cho ngày cuối tháng.

**`round_vnd` làm tròn xuống, không phải gần nhất.** `app/money.py:43` dùng `amount // 1000 * 1000`; `round_vnd(1500)` ra `1000`, `round_vnd(-1500)` ra `-2000` (xa 0 hơn). Docstring nói "nearest thousand" — mô tả sai hành vi của chính nó. Hàm này áp lên chênh lệch thu chi qua filter `vnd_rounded`, mà chênh lệch có thể âm.

**`fund_balance` không lọc trạng thái.** `app/services/reports.py:16-19` cộng mọi khoản chi kể cả đã huỷ, khác với `monthly_report` vốn lọc `EXPENSE_ACTIVE`.

**`category` không được kiểm với `EXPENSE_CATEGORIES`.** `app/services/ledger.py:145` chỉ mặc định `"Khác"` khi rỗng, không đối chiếu danh sách hợp lệ.

## Kiểm thử

Fixture trong `conftest.py` cấp CSDL tạm riêng cho từng test. Các test hiện tại đều xanh nhưng **không bao phủ** biên ngày cuối tháng và `round_vnd` với số âm — đừng coi test xanh là bằng chứng hai chỗ đó đúng.

## Nguồn yêu cầu

`docs/issues/` là phiếu báo lỗi từ thủ quỹ, `docs/ideas.md` là ý tưởng cho dự án cuối khoá. Cả hai là đặc tả thô, cần làm rõ phạm vi trước khi cài đặt.

## Không được làm

- Không commit `.env` (chỉ commit `.env.example`).
- Không đưa dữ liệu thật vào kho. Mật khẩu demo lộ trong `app/auth.py:38-41` là cố ý.
