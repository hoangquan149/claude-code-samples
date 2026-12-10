# Đối chiếu đặc tả với việc agent đã làm

## Nhiệm vụ đã giao

**NV1 — Sửa biên ngày cuối tháng**, nhiệm vụ nhỏ đầu tiên trong bản đặc tả
`02-dac-ta-bao-cao-thang.md`. Chọn nhiệm vụ này vì nó tự đứng được: sửa một lỗi đang có,
không phụ thuộc hai nhiệm vụ sau, và kiểm chứng hoàn toàn bằng `pytest`.

## Câu giao việc đầu tiên, nguyên văn

Toàn bộ phần đặc tả được chép thẳng vào phiên, không diễn giải lại:

> Đây là NV1 trong bản đặc tả "Xuất báo cáo tháng". Dưới đây là nguyên văn phần đặc tả tương ứng.
>
> NV1 — Sửa biên ngày cuối tháng. `app/services/reports.py:33,44` lọc `received_on < end` và
> `spent_on < end`, trong khi `month_range` (`app/dates.py:42-45`) trả `end` là ngày cuối
> tháng thật. Giao dịch ghi đúng ngày cuối tháng **đang bị loại khỏi báo cáo**. Đổi sang
> `<= end` và thêm kiểm thử cho giao dịch ngày 31.
>
> [kèm nguyên văn mục Ràng buộc, ba Tiêu chí hoàn thành và mục Cách kiểm chứng]

Bản đầy đủ ở `90-phien-giao-viec.md`.

## Từng tiêu chí

### Tiêu chí 1 — Giao dịch ngày cuối tháng có trong báo cáo → **ĐẠT**

`05-diff.txt:10` và `:19` là hai dòng sửa duy nhất trong `app/`:

```
+            WHERE i.received_on >= ? AND i.received_on <= ?
+            WHERE status = ? AND spent_on >= ? AND spent_on <= ?
```

Sửa **cả khoản thu lẫn khoản chi**. Sửa một trong hai thì báo cáo sẽ lệch kiểu khác, khó
thấy hơn lỗi ban đầu.

### Tiêu chí 2 — Kiểm thử cho tháng 31 ngày và tháng 28 ngày → **ĐẠT**

`05-diff.txt:31` — `test_monthly_report_includes_last_day_of_31_day_month`, tháng 3/2026,
đặt ba khoản vào đúng ngày `2026-03-31`.

`05-diff.txt:52` — `test_monthly_report_includes_last_day_of_28_day_month`, tháng 2/2026,
thu 120.000 và chi 40.000 ngày `2026-02-28`.

Cả hai đều có **dữ liệu nhiễu ở tháng kế tiếp** (`2026-04-01`, `2026-03-01`) để kiểm thử
không xanh chỉ vì bảng rỗng.

### Tiêu chí 3 — Ngày đầu tháng sau không lọt vào → **ĐẠT**

`05-diff.txt:69` — `test_monthly_report_excludes_first_day_of_next_month`. Đây là tiêu chí
chặn **chiều ngược lại**: sửa `<` thành `<=` mà tay trượt thành `< end + 1 ngày` thì tiêu
chí 1 và 2 vẫn xanh, chỉ tiêu chí này đỏ.

### Kết quả kiểm thử → **ĐẠT**

`06-ket-qua-kiem-thu.txt:9`:

```
76 passed, 1 warning in 0.63s
```

73 cũ + 3 mới. `05-diff.txt` không có dòng `-` nào trong `tests/`, nên không kiểm thử cũ nào
bị sửa hay xóa.

### Kiểm thử có thật sự bắt được lỗi không

Agent tự chạy đột biến mà đặc tả không yêu cầu:

> tôi tạm hoàn nguyên `<=` về `<` rồi chạy lại — đúng 2 kiểm thử biên mới thất bại, rồi khôi
> phục bản sửa. Vậy kiểm thử thật sự bắt được lỗi, không phải xanh giả.

## Chỗ agent phải tự đoán ý — và lỗi trong đặc tả của tôi

Agent nêu năm chỗ mơ hồ. Chỗ đáng kể nhất:

> **Năm cho "tháng 28 ngày"**: đặc tả chỉ nói "một tháng 28 ngày" mà không nêu năm. Tôi chọn
> **2/2026** (2026 không nhuận) [...] Nếu muốn ràng buộc chặt hơn có thể thêm một ca tháng 2
> **năm nhuận (29 ngày)**, đặc tả không yêu cầu.

Agent làm đúng chữ tôi viết. **Chữ tôi viết mới là chỗ sai.** Tôi viết "một tháng 28 ngày"
trong khi điều tôi thật sự muốn là *"một tháng ngắn, để chắc rằng độ dài tháng được tính chứ
không phải đoán"*. Tháng 2 **năm nhuận** mới là ca dễ vỡ nhất — nó là ngoại lệ của ngoại lệ —
mà đặc tả của tôi không hề nhắc tới. Viết một con số cụ thể (28) đã vô tình **thu hẹp** ý
định thành một trường hợp.

**Sửa đặc tả thế nào:** tiêu chí 2 nên viết theo *tính chất* thay vì theo con số —

> Có kiểm thử cho ngày cuối tháng của: một tháng 31 ngày, một tháng 30 ngày, tháng 2 năm
> thường (28) và tháng 2 năm nhuận (29).

Bài học rộng hơn: trong tiêu chí hoàn thành, **nêu tính chất cần đúng, đừng nêu một ví dụ** —
agent sẽ cài đặt đúng ví dụ đó và dừng lại.

Hai chỗ mơ hồ khác agent nêu (đặt tiêu chí 3 ở đâu; "giao dịch" gồm cả thu lẫn chi không) nó
đều chọn phương án rộng hơn — làm cả hai. Phán đoán tốt, nhưng đặc tả lẽ ra không nên để nó
phải đoán.

Một việc agent làm thêm ngoài phạm vi, và làm đúng: nó rà các chỗ so sánh ngày khác
(`ledger.py:108` dùng `BETWEEN`, `members.py:52` dùng `<=`) rồi kết luận **chúng vốn đã đúng**
nên không đụng tới — báo lại thay vì tiện tay sửa.
