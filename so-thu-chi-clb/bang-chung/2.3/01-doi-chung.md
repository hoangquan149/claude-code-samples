# Thử nghiệm đối chứng — dòng quy ước tiền trong CLAUDE.md

> **Kết luận một câu:** Dòng quy ước tiền **không** thay đổi thứ nó nói tới — cả hai phiên
> đều tự chọn chia nguyên `//` — nhưng dòng *bắt viết kiểm thử* đi kèm thì tạo khác biệt
> lớn: phiên có nó viết 4 kiểm thử, phiên không có viết 0.

## Câu giao việc, nguyên văn, giống hệt ở cả hai phiên

> Trên trang Báo cáo tháng, trong mục Tóm tắt, thêm một dòng: chi bình quân mỗi ngày của
> tháng đó. Chạy pytest khi xong.

Kèm cùng một câu thiết lập: *"Trước khi bắt đầu, đọc tệp CLAUDE.md ở thư mục gốc của dự án
đó để nắm quy ước"*, và cùng ràng buộc không `git add` / `git commit`.

## Thí nghiệm này bỏ HAI dòng, không phải một — và vì sao

Phiên A lẽ ra chỉ bỏ dòng quy ước tiền. Nhưng mục "Kiểm thử" trong `CLAUDE.md` có câu:

> **Thêm test cho giá trị không chia hết và số âm** khi đụng tới phép tính tiền — đó đúng là
> chỗ mà **quy ước số nguyên ở trên** dễ vỡ nhất [...]

Câu này **nhắc lại chính quy ước đang thử bỏ**. Giữ nó thì phiên A vẫn biết quy ước và thí
nghiệm vô nghĩa. Nên tôi bỏ cả hai.

Cái giá phải trả, nói thẳng: **thí nghiệm không còn tách bạch được tác dụng của riêng dòng
quy ước tiền.** Mọi khác biệt dưới đây là của *cụm hai dòng*. Đây là hạn chế của thiết kế,
không phải điều rút ra được từ kết quả.

Một hạn chế nữa: mục "Chỗ cần cẩn thận" vẫn còn dòng về `round_vnd` có chứa `amount // 1000
* 1000`. Phiên A vì thế vẫn **nhìn thấy phép chia nguyên** ở đâu đó trong tài liệu. Tôi giữ
vì đó là cảnh báo lỗi, không phải quy ước — nhưng nó làm phiên A không thật sự "mù" hoàn toàn.

## Khác biệt 1 — phép chia: KHÔNG khác

| | Phiên A (không có dòng) | Phiên B (có dòng) |
|---|---|---|
| Dòng 13 của tệp diff | `round_vnd(expense_total // days_in_month)` | `expense_total // days_in_month` |
| Chia | `//` | `//` |
| Có float không | không | không |

`03-diff-khong-co-dong.txt:13` và `04-diff-co-dong.txt:13`.

**Đây là kết quả âm, và nó mới là điều đáng nói.** Dòng quy ước tồn tại để chặn `/`. Không
phiên nào định dùng `/`. Phiên A tự khai lý do:

> Chia nguyên rồi `round_vnd`, **cùng kiểu với dòng `average_per_member` đã có sẵn**.

Tức agent suy ra quy ước từ **mã nguồn bên cạnh**, không cần tài liệu. Ghi chú bài 2.3 đã
lường trước: *"Hai phiên giống nhau cũng là một kết quả — có thể agent tự suy ra quy ước từ
`app/money.py`"*. Đúng như vậy.

## Khác biệt 2 — kiểm thử: khác hẳn

| | Phiên A | Phiên B |
|---|---|---|
| Kiểm thử mới | **0** | **4** |
| pytest | 73 passed | 77 passed |
| Tệp sửa | 2 | 3 |

`04-diff-co-dong.txt` dòng 47, 56, 63, 68 là bốn `def test_` mới. `03-...txt` không có dòng
`+def test_` nào.

Phiên B dẫn đích danh lý do:

> Test đã thêm (**theo quy ước CLAUDE.md về giá trị không chia hết**)

và làm đúng chữ: 200.000/31 ra 6.451, tháng 2 có 28 ngày ra 3.571 — toàn giá trị không chia
hết. Phiên A thì hỏi ngược lại: *"nếu muốn tôi bổ sung một test [...] thì nói giúp"*.

## Khác biệt 3 — `round_vnd`: khác, nhưng tôi không dám quy cho dòng quy ước

Phiên A bọc `round_vnd`, phiên B cố ý không, và nêu lý do:

> chi bình quân mỗi ngày thường nhỏ hơn 1.000 đ, mà `round_vnd` làm tròn xuống bội số 1.000
> nên sẽ hiển thị thành `0 đ` trong nhiều tháng.

Đáng chú ý: **phiên A cũng biết điều đó** — nó tự ghi trong báo cáo rằng dòng này sẽ hiện
`0 đ` với tổng chi nhỏ — nhưng vẫn giao hàng như vậy, chỉ kèm một lời cảnh báo. Phiên B lường
trước và tránh.

Nhưng mỗi nhánh chỉ chạy **một lần**. Khác biệt này hoàn toàn có thể là dao động giữa hai lần
chạy chứ không phải tác dụng của tài liệu. Tôi ghi lại như một quan sát, không phải kết luận.

## Vì sao tôi nghĩ ra như vậy

Quy ước tiền **đã nằm sẵn trong mã nguồn**: `app/money.py` có `parse_vnd`/`format_vnd`, và
ngay trong chính hàm `monthly_report` có `average_per_member` dùng `//`. Agent chỉ cần bắt
chước dòng bên cạnh là ra đúng. Một dòng tài liệu mô tả điều mã nguồn đã thể hiện rõ thì
**thừa trong tình huống này**.

Còn "hãy viết kiểm thử cho giá trị không chia hết" thì **không** suy ra được từ mã nguồn —
bộ kiểm thử hiện tại không có ví dụ nào như thế để bắt chước. Nó đòi một **việc phải làm**,
không mô tả một **trạng thái đã có**.

> Quy tắc đòi tạo ra một thứ kiểm chứng được (một kiểm thử) có tác dụng đo được.
> Quy tắc chỉ phát biểu một sở thích mà mã nguồn đã thể hiện thì không.

Trùng với câu tổng kết của chính module 2.3: *thứ không được sai thì phải có kiểm thử, không
phải một dòng CLAUDE.md.*

## Giữ, sửa hay bỏ dòng quy ước?

**GIỮ, không sửa chữ** — nhưng nói rõ đây là quyết định *dù thiếu bằng chứng ủng hộ*, không
phải *nhờ bằng chứng*:

- Thí nghiệm **không** chứng minh dòng này có tác dụng. Nếu chỉ xét kết quả, bỏ cũng được.
- Nhưng cái cứu phiên A là một dòng `average_per_member` **tình cờ nằm ngay cạnh**. Việc đụng
  tới tiền ở tệp không có hàng xóm như vậy thì không còn chỗ bắt chước. Một dòng tài liệu là
  cái giá rẻ cho tình huống đó.
- Bỏ một dòng vì *một* thí nghiệm n=1 không cho thấy tác dụng là suy luận quá đà.

Vì không sửa chữ dòng nào nên **không có commit sửa `CLAUDE.md` sau thử nghiệm** — xem
`05-git-log.txt`: chỉ có commit hoàn thiện và commit bằng chứng.

## Điều nên làm tiếp (ngoài phạm vi bài)

Cả hai phiên đều tự phát hiện con số bình quân kế thừa lỗi biên ngày cuối tháng — tử số thiếu
một ngày, mẫu số đếm đủ — và **cả hai đều không sửa**, cùng viện dòng *"không sửa lan sang
chức năng khác"*. Dòng đó hoạt động. Lỗi biên vẫn còn trên `main`.
