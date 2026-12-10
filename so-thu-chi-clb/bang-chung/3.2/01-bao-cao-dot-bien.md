# Báo cáo kiểm thử đột biến — bài 3.2

Nhánh `bai-3-2`, tách từ `bai-3-1` (đã sửa ba lỗi của bài trước).
Mọi kết quả chạy được trích từ `02-ket-qua-chay.txt`, theo đúng tiêu đề ghi trong ngoặc.

Cách tìm: quét toàn bộ `tests/` bằng AST, lọc ra hàm `test_` không có `assert` nào và
hàm có `assert` nằm trong vòng lặp. Mười hàm không có `assert` đều là `pytest.raises`
hợp lệ, nên không phải kiểm thử rỗng. Hai kiểm thử dưới đây **có** `assert`, nhưng phép so
không ràng buộc điều mà tên hàm tuyên bố — đó mới là dạng rỗng cài sẵn.

---

## Kiểm thử 1 — `tests/test_reports.py::test_monthly_report_page`

### Mã kiểm thử cũ

```python
def test_monthly_report_page(treasurer_client):
    response = treasurer_client.get("/reports/monthly", params={"month": "2026-03"})
    assert response is not None
```

### Dạng rỗng và vì sao

Phép so luôn đúng, không phụ thuộc mã nguồn. `TestClient.get()` **không bao giờ** trả về
`None`: nó trả về một đối tượng `Response` kể cả khi máy chủ đáp 403, 404 hay 500. Tên hàm
hứa rằng trang Báo cáo tháng mở được, nhưng câu `assert` chỉ xác nhận "có gọi được hàm".
Mã nguồn hỏng cỡ nào thì kiểm thử này vẫn xanh.

### Đột biến

Làm hỏng đúng điều tên kiểm thử tuyên bố: thủ quỹ không qua được cổng phân quyền của trang.

```diff
--- a/so-thu-chi-clb/app/routes/reports.py
+++ b/so-thu-chi-clb/app/routes/reports.py
@@ -27,7 +27,7 @@ def report_monthly(
     user: User = Depends(get_current_user),
     conn: sqlite3.Connection = Depends(get_db),
 ):
-    require_role(user, ROLE_TREASURER)
+    require_role(user, "khong-ton-tai-vai-tro")
```

### Kết quả kiểm thử cũ

| Lần chạy | Tiêu đề trong `02-ket-qua-chay.txt` | Kết quả |
|---|---|---|
| Trước đột biến | `===== Kiểm thử 1: trước đột biến =====` | `1 passed, 1 warning in 0.08s` |
| Dưới đột biến | `===== Kiểm thử 1: dưới đột biến =====` | `1 passed, 1 warning in 0.07s` |

**Xanh cả hai lần.** Trang báo cáo tháng trả 403 cho chính thủ quỹ — hỏng hoàn toàn —
mà kiểm thử không hề hay biết. Đây là bằng chứng nó rỗng.

### Bản viết lại

```python
def test_monthly_report_page(treasurer_client):
    response = treasurer_client.get("/reports/monthly", params={"month": "2026-03"})
    assert response.status_code == 200
    assert "Báo cáo tháng 2026-03" in response.text
```

Dưới đúng đột biến cũ (`===== Kiểm thử 1 viết lại, dưới đột biến =====`):

```
>       assert response.status_code == 200
E       assert 403 == 200
E        +  where 403 = <Response [403 Forbidden]>.status_code
FAILED tests/test_reports.py::test_monthly_report_page - assert 403 == 200
```

Trên mã nguồn gốc (`===== Kiểm thử 1 viết lại, mã nguồn gốc =====`): `1 passed, 1 warning in 0.07s`.

### Khôi phục

```
$ git restore app/routes/reports.py
$ git status --short -- app      → không in ra dòng nào
$ git diff --stat -- app         → không in ra dòng nào
```

---

## Kiểm thử 2 — `tests/test_expenses.py::test_member_cannot_cancel_expense`

### Mã kiểm thử cũ

```python
def test_member_cannot_cancel_expense(member_client, add_expense):
    expense = add_expense("2026-03-10", 120_000)
    response = member_client.post(f"/expenses/{expense.id}/cancel", follow_redirects=False)
    assert response.status_code != 200
```

### Dạng rỗng và vì sao

Phép so quá lỏng, và lỏng đúng về phía nguy hiểm. Khi hủy **thành công**, route trả về
`RedirectResponse(..., status_code=303)`. Mà `303 != 200` là đúng, nên kiểm thử vẫn xanh
ngay cả khi thành viên thường hủy được khoản chi — tức đúng điều tên hàm nói là không được
phép. Kiểm thử còn không hề đụng tới trạng thái khoản chi sau lời gọi.

So với hàm anh em ngay phía trên nó, `test_member_cannot_create_expense`, vốn đòi đúng mã
403 **và** kiểm `list_expenses(conn) == []`, thì chỗ thiếu càng rõ.

### Đột biến

```diff
--- a/so-thu-chi-clb/app/routes/expenses.py
+++ b/so-thu-chi-clb/app/routes/expenses.py
@@ -89,7 +89,7 @@ def expense_cancel(
     user: User = Depends(get_current_user),
     conn: sqlite3.Connection = Depends(get_db),
 ):
-    require_role(user, ROLE_TREASURER)
+    pass  # DOT BIEN: bo require_role(user, ROLE_TREASURER)
```

### Kết quả kiểm thử cũ

| Lần chạy | Tiêu đề trong `02-ket-qua-chay.txt` | Kết quả |
|---|---|---|
| Trước đột biến | `===== Kiểm thử 2: trước đột biến =====` | `1 passed, 1 warning in 0.05s` |
| Dưới đột biến | `===== Kiểm thử 2: dưới đột biến =====` | `1 passed, 1 warning in 0.04s` |

**Xanh cả hai lần**, trong khi đột biến vừa mở ra một lỗ hổng phân quyền thật: bất kỳ
thành viên thường nào cũng hủy được mọi khoản chi của câu lạc bộ. Nếu lỗi này lọt vào mã
nguồn thật, bộ kiểm thử sẽ báo toàn xanh.

### Bản viết lại

```python
def test_member_cannot_cancel_expense(member_client, conn, add_expense):
    expense = add_expense("2026-03-10", 120_000)
    response = member_client.post(f"/expenses/{expense.id}/cancel", follow_redirects=False)
    assert response.status_code == 403
    assert get_expense(conn, expense.id).status == "active"
```

Câu `assert` thứ hai mới là chỗ quan trọng: nó kiểm **hậu quả** chứ không chỉ mã trả về.
Dù route có đổi sang trả mã nào khác, khoản chi vẫn phải còn hiệu lực.

Dưới đúng đột biến cũ (`===== Kiểm thử 2 viết lại, dưới đột biến =====`):

```
>       assert response.status_code == 403
E       assert 303 == 403
E        +  where 303 = <Response [303 See Other]>.status_code
FAILED tests/test_expenses.py::test_member_cannot_cancel_expense - assert 303...
```

Con số `303` trong dòng `E` chính là mã mà bản cũ đã chấp nhận, vì nó khác `200`.

Trên mã nguồn gốc (`===== Kiểm thử 2 viết lại, mã nguồn gốc =====`): `1 passed, 1 warning in 0.04s`.

### Khôi phục

```
$ git restore app/routes/expenses.py
$ git status --short -- app      → không in ra dòng nào
$ git diff --stat -- app         → không in ra dòng nào
```

---

## Một ứng viên thứ ba, chưa chạy đột biến

`tests/test_members.py::test_member_dues_summary` chỉ có `assert "total_paid" in summary`:
kiểm khoá tồn tại, không kiểm giá trị. Nếu `member_dues_summary` cộng sai hoàn toàn, nó vẫn
xanh. Đề yêu cầu ít nhất hai kiểm thử nên tôi dừng ở hai, và ghi chỗ này lại để không
nhận vơ là đã chứng minh — chưa chạy đột biến cho nó.

## Không có đột biến nào bị commit

Hai bản vá lưu ngoài kho, tại thư mục tạm của phiên làm việc, không nằm trong cây Git.
`05-diff.txt` chỉ chứa thay đổi trong `tests/`; `app/` không đổi một dòng nào ở nhánh này.
