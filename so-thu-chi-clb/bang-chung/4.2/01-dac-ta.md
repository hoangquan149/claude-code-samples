# Đặc tả — Nhập thành viên từ tệp CSV

Nguồn: `docs/ideas.md`, ý tưởng 5. Lời chị Thu Hà: *"tải lên tệp CSV xuất từ bảng tính,
xem trước ai sẽ được thêm, rồi mới xác nhận."*

## Ba câu hỏi cần làm rõ

### 1. Tệp có những cột nào?

Bắt buộc có dòng tiêu đề, với ba cột: `ho_ten`, `ma_sinh_vien`, `ngay_tham_gia`.

- **Thứ tự cột không quan trọng** — đọc theo tên trong dòng tiêu đề, vì bảng tính đăng ký
  của câu lạc bộ có thể được sắp lại bất cứ lúc nào.
- **Cột thừa bị bỏ qua** — tệp xuất từ bảng tính thường kèm cột số thứ tự, số điện thoại,
  lớp. Không bắt chị Thu Hà phải xóa chúng trước khi tải lên.
- Thiếu một trong ba cột bắt buộc: từ chối **cả tệp**, báo rõ thiếu cột nào. Đây là lỗi của
  tệp chứ không phải của một dòng, nên xem trước cũng vô nghĩa.
- Mã hóa UTF-8. `ngay_tham_gia` dạng `YYYY-MM-DD`, đúng như phần còn lại của ứng dụng.

### 2. Xử lý dòng lỗi và dòng trùng mã sinh viên ra sao?

**Không dừng ở dòng lỗi đầu tiên.** Đọc hết tệp, phân loại từng dòng, rồi hiện bảng xem
trước. Mỗi dòng rơi vào đúng một trong bốn nhóm:

| Nhóm | Nghĩa | Khi xác nhận |
|---|---|---|
| `them_moi` | hợp lệ, mã chưa có trong sổ | được thêm |
| `da_co` | mã sinh viên đã có trong sổ | bỏ qua, không đụng tới người cũ |
| `trung_trong_tep` | mã bị lặp lại ở dòng sau trong cùng tệp | bỏ qua, giữ dòng đầu |
| `loi` | sai định dạng (họ tên, mã, ngày) | bỏ qua, hiện lý do |

Lý do chọn cách này: danh sách đăng ký đầu năm luôn có vài dòng bẩn. Bắt sửa tệp rồi tải
lại từ đầu là đúng cái việc tay chân mà chức năng này sinh ra để bỏ đi. Thà nhập được 18
người đúng và chỉ ra 2 dòng sai, còn hơn từ chối cả 20.

**Dòng lỗi không bao giờ được nhập.** Không đoán, không tự sửa. Mỗi dòng lỗi hiện số dòng
trong tệp và lý do nguyên văn từ `MemberError`.

### 3. Có cho nhập lại cùng một tệp hai lần không?

**Có.** Lần thứ hai mọi dòng rơi vào nhóm `da_co`, không ai bị thêm trùng, không ai bị sửa.

Chốt như vậy vì mã sinh viên đã là khóa duy nhất ở tầng cơ sở dữ liệu, nên việc chặn nhập
lại không thêm được bảo vệ nào — nó chỉ làm chị Thu Hà sợ không dám bấm. Trường hợp thật
hay gặp: tải lên tệp 20 người, 2 dòng sai, sửa 2 dòng đó trong bảng tính rồi xuất lại **cả
tệp** và tải lên lần nữa. Cách này khiến thao tác đó chạy đúng.

## Phạm vi

1. `parse_members_csv(text, conn)` — đọc tệp, phân loại từng dòng, trả về bản xem trước.
   Không ghi cơ sở dữ liệu.
2. `import_members(conn, rows)` — thêm các dòng nhóm `them_moi`, dùng lại `create_member`.
3. Ba trang: tải tệp lên → xem trước → xác nhận. Chỉ thủ quỹ.

## Điều không làm

- Không cập nhật người đã có. Trùng mã thì bỏ qua, không ghi đè. Sửa thông tin là việc khác.
- Không xóa ai.
- Không đoán mã hóa ngoài UTF-8, không đọc `.xlsx`. Bảng tính nào cũng xuất được CSV UTF-8.
- Không lưu tệp đã tải lên vào đĩa. Đọc trong bộ nhớ rồi bỏ.
- Không nhập nền hay theo lô lớn. Danh sách đầu năm cỡ vài chục dòng.

## Cách kiểm chứng

Viết kiểm thử **trước** mã nguồn, mỗi bước một commit:

- Phân loại: tệp có đủ bốn nhóm dòng trong một lần đọc, kiểm đúng nhóm của từng dòng.
- Thiếu cột bắt buộc: từ chối cả tệp, không ghi gì.
- Thứ tự cột đảo và có cột thừa: vẫn đọc đúng.
- Nhập hai lần cùng một tệp: sau lần hai, số thành viên không đổi.
- Dòng lỗi: không được vào cơ sở dữ liệu.
- Phân quyền: thành viên thường không mở được trang nhập, và không nhập được.

Chạy toàn bộ `pytest` sau mỗi commit; không kiểm thử nào đang xanh được phép đỏ đi.
