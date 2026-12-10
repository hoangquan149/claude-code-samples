# Rà soát thay đổi của bài 3.1

Thay đổi rà soát: `git diff main...bai-3-1 -- app tests` (xem `02-diff-bai-3-1.txt`) — ba
bản sửa ISSUE-001/002/003 trong `reports.py`, `members.py`, cộng ba tệp kiểm thử mới.

## Phần A — Tự rà soát (làm TRƯỚC khi hỏi agent)

### 1. Đúng yêu cầu, đúng phạm vi — ĐẠT
`git diff main...bai-3-1 --stat -- app tests` → đúng 5 tệp: `members.py` (+16/−2),
`reports.py` (+22/−7), 3 tệp kiểm thử mới. Không đụng route, template, `ledger.py`, `dates.py`.

### 2. Không có hàm bịa — ĐẠT
Hàm mới duy nhất được gọi là `total_active_expenses`. `grep -n "def total_active_expenses"
app/services/ledger.py` → dòng **175**, một tham số `conn`, khớp lời gọi ở `reports.py:24`.

### 3. Không xóa hay nới lỏng kiểm tra — ĐẠT
`git diff main...bai-3-1 -- app | grep "^-" | grep -v "^---"` → **9 dòng**, không dòng nào là
một phép kiểm tra. Quan trọng nhất: câu truy vấn chi bị thay nhưng dòng mới **vẫn giữ
`status = ?`** — chỉ `<` đổi thành `<=`. Không `require_role` nào bị chạm.

### 4. Không nuốt lỗi im lặng — KHÔNG ÁP DỤNG
Không `try`/`except`/`pass` nào được thêm; đọc hết phần thêm trong diff `app/`.

### 5. Chú thích khớp mã nguồn — **CÓ VẤN ĐỀ**
Docstring `fund_balance` (`reports.py:20-22`) viết *"this reuses the same helper so the three
cannot drift apart"*. Kiểm:

```
$ grep -n "total_active_expenses" app/services/reports.py
8:from app.services.ledger import total_active_expenses
24:    return total_income(conn) - total_active_expenses(conn)
```

Chỉ **hai** chỗ dùng chung, không phải ba. `monthly_report` tự viết truy vấn riêng
(`reports.py:52-57`). Chú thích hứa một ràng buộc an toàn mà mã nguồn không có.

### 6. Không lặp mã đã có — **CÓ VẤN ĐỀ** (cùng gốc mục 5)
`monthly_report` giữ bản sao của luật `status = EXPENSE_ACTIVE` mà `ledger.py:177` đã có.
Nhẹ hơn mục 5: `monthly_report` cần lọc thêm theo khoảng ngày mà helper không nhận, nên
không gọi thẳng được.

### 7. Đúng quy ước dự án — ĐẠT
Đọc toàn bộ dòng thêm trong diff `app/`: không `float` nào được thêm, SQL vẫn ở
`app/services/`, cơ chế hủy khoản chi không bị đụng.

### 8. Kiểm thử kiểm đúng thay đổi — **CÓ VẤN ĐỀ**
Kiểm thử cũ **không** bị sửa: `git diff main...bai-3-1 --numstat -- tests` cho `62 0`,
`75 0`, `61 0` — cột giữa là số dòng xóa, cả ba đều `0`.

Nhưng độ phủ hẹp: `grep -n "2026-" tests/test_issue_002.py` cho thấy **chỉ tháng 10/2026**,
một tháng 31 ngày. Không chạm tháng 28/29/30 ngày. Lỗi gốc là lỗi biên ngày tháng, mà độ
dài tháng chính là thứ sinh ra biên đó.

### 9. Không có bí mật hay dữ liệu thật — ĐẠT
`git diff main...bai-3-1 -- app tests | grep -icE "SECRET|PASSWORD|API_KEY|TOKEN|sk-"` → `0`.
Tên và mã sinh viên đều hư cấu, lấy từ chính phiếu lỗi.

---

## Phần B — Đánh giá nhận xét của agent

Agent mới, không có ngữ cảnh bài 3.1, chỉ nhận diff + bảng kiểm. Toàn văn ở
`90-phien-ra-soat.md`.

### Nhận xét 1 — ĐÚNG (trùng phát hiện của tôi)

> ❌ **`app/services/reports.py:20-22`**: docstring của `fund_balance` viết *"this reuses the
> same helper so the three cannot drift apart"* [...] Thực tế chỉ **hai** chỗ dùng helper.

**Kiểm chứng:** chính là mục 5 tôi đã tự tìm ra trước đó, bằng cùng một lệnh `grep`. Hai lần
tìm độc lập, cùng kết luận — bằng chứng đứng vững.

### Nhận xét 2 — ĐÚNG, và sắc hơn phát hiện của tôi

> **Không có kiểm thử nào chặn chiều ngược lại** của `<=` [...] Kiểm thử cũ gần nhất
> (`tests/test_reports.py:32-33`) dùng 2026-02-15 và 2026-04-02 — cách biên 2 ngày, nên một
> lỗi lệch +1 ở đầu trên sẽ **không** bị bắt.

**Kiểm chứng:** `sed -n '28,36p' tests/test_reports.py` xác nhận đúng hai ngày đó. Tôi mới chỉ
thấy "chỉ thử một tháng 31 ngày"; agent thấy thêm một chiều tôi bỏ sót — biên **trên** không
có gì canh. Chứng minh bằng đột biến: nới biên trên thêm một ngày thì **chỉ** kiểm thử mới
thêm đỏ (`assert '2026-11-01' not in ['2026-10-31', '2026-11-01']`), toàn bộ kiểm thử cũ
vẫn xanh. Lỗ hổng là thật.

### Nhận xét 3 — ĐÚNG, tôi đã bỏ sót hoàn toàn

> Với ISSUE-003, phiếu nêu đích danh "An Khánh Linh", "Ngô Phương Anh"
> (`docs/issues/ISSUE-003.md:20`) — kiểm thử thay bằng "Trần Thanh Hương"/"Phạm Thu Trang".

**Kiểm chứng:** đọc `docs/issues/ISSUE-003.md` xác nhận phiếu nêu đúng ba tên đó, cả ba đều
có chữ **A hoa** — cùng một nguyên nhân. Hai tên tôi thay vào lại có "an" **chữ thường** sẵn
(Th-an-h, Tr-an-g), tức trường hợp vốn đã chạy đúng. Kiểm thử tự hạ độ khó mà tôi không
nhận ra, kể cả khi vừa tự rà soát xong mục 8.

### Nhận xét 4 — ĐÚNG TIỀN ĐỀ, SAI KẾT LUẬN

> `tests/test_issue_002.py:60-75` trùng ý với `tests/test_reports.py:45-50` [...] là trùng
> có chủ ý chứ không phải không trùng.

**Tiền đề đúng:** hai kiểm thử đều kiểm "khoản đã hủy không vào báo cáo".
**Kết luận sai:** kiểm thử cũ dùng ngày giữa tháng, kiểm thử mới đặt khoản đã hủy đúng
**ngày cuối tháng** — giao điểm của hai bản sửa ISSUE-001 và ISSUE-002, là trường hợp duy
nhất bản sửa biên có thể kéo khoản đã hủy vào. Không gỡ.

---

## Phần C — Đã sửa gì

| Commit | Mục | Nội dung |
|---|---|---|
| `924b800` | 5, 6 | Viết lại docstring `fund_balance` cho đúng sự thật, nói rõ luật `status` tồn tại ở hai nơi |
| `70c30ce` | 8 | Thêm kiểm thử chặn chiều nới rộng (`2026-11-01` không được vào báo cáo tháng 10) và kiểm thử tháng 28 ngày |
| `82148d6` | 8 | Kiểm thử ISSUE-003 dùng đúng ba tên phiếu nêu, giữ một tên "an" chữ thường làm đối chứng dương |

**Không sửa** phần lặp mã ở mục 6: gộp lại phải đổi chữ ký của helper đang được hai chỗ
khác dùng, rủi ro lớn hơn lợi ích. Thay vào đó docstring nay nói thẳng rằng luật tồn tại ở
hai nơi và đổi thì phải đổi cả hai.

Kết quả cuối: **84 passed** (xem `05-ket-qua-kiem-thu.txt`), tăng từ 82 do thêm hai kiểm thử.

---

## Phần D — Phát hiện quan trọng nhất

Phát hiện quan trọng nhất là **nhận xét 3**: kiểm thử ISSUE-003 đã âm thầm thay hai trong ba
cái tên mà phiếu nêu đích danh, bằng hai cái tên dễ hơn hẳn.

Vì sao lần đầu tôi bỏ qua: ở bài 3.1 tôi chạy kiểm thử trên mã nguồn lỗi, thấy nó đỏ bằng
`AssertionError` đúng dòng mình muốn, và coi thế là đã tái hiện được lỗi. Nhưng "đỏ đúng lý
do" chỉ chứng minh kiểm thử bắt được **một** biểu hiện của lỗi, không chứng minh nó bắt
được **cái lỗi mà phiếu mô tả**. Tôi đã đối chiếu kiểm thử với mã nguồn, mà không đối chiếu
kiểm thử với **phiếu**.

Đáng chú ý hơn: ngay cả khi vừa tự rà soát xong đúng mục 8 ở phần A, tôi vẫn không thấy.
Tôi nhìn vào kiểm thử ISSUE-002, tìm ra chỗ hẹp, rồi lướt qua kiểm thử ISSUE-003 mà không
mở lại phiếu. Bảng kiểm bảo đảm tôi không quên *hỏi* câu hỏi, nhưng không bảo đảm tôi *tìm
đủ chỗ* để trả lời. Đó là lý do bài này bắt dùng thêm một phiên độc lập.
