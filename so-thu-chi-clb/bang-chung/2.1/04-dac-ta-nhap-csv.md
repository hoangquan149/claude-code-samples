# Đặc tả — Nhập danh sách thành viên từ tệp CSV

## Mục tiêu

Thủ quỹ nạp danh sách thành viên từ tệp CSV thay vì gõ tay từng người, và **nhìn thấy trước
chuyện gì sẽ xảy ra** rồi mới quyết định có nhập hay không.

## Giả định đã chốt

| Câu | Chốt | Vì sao |
|---|---|---|
| Dòng sai định dạng | **Xem trước rồi thủ quỹ chọn** | Nhập nhầm thành viên thì phải sửa tay từng người; xem trước rẻ hơn nhiều so với dọn hậu quả |
| Nạp lại cùng tệp | **Chặn theo mã sinh viên** | Mã sinh viên là định danh thật; trùng mã gần như chắc chắn là cùng một người |

Hệ quả: quy trình **hai bước** (tải tệp → xem trước → xác nhận), chậm hơn một bước nhưng
không có thao tác nào không hoàn tác được xảy ra ngoài ý muốn.

## Phạm vi

**Làm:** trang tải tệp CSV; đọc và phân loại từng dòng; bảng xem trước; nút xác nhận chỉ
nhập các dòng hợp lệ và mới.

**Không làm:** không sửa thành viên đã có (chỉ thêm mới); không xóa ai; không nhập khoản thu
chi từ CSV; không xuất CSV; không nhận Excel `.xlsx`.

## Chia thành nhiệm vụ nhỏ

- **NV1 — Hàm đọc và phân loại.** Nhận nội dung tệp, trả về từng dòng kèm nhãn phân loại.
  Thuần service, kiểm bằng `pytest`, chưa có giao diện.
- **NV2 — Trang tải tệp và bảng xem trước.**
- **NV3 — Xác nhận và ghi vào CSDL**, kèm báo cáo đã thêm bao nhiêu, bỏ qua bao nhiêu.

NV1 tách riêng vì **phân loại là chỗ dễ sai nhất** và kiểm được hoàn toàn bằng kiểm thử,
không cần bấm chuột.

## Bốn nhóm phân loại

Mỗi dòng rơi vào đúng một nhóm:

| Nhóm | Nghĩa | Khi xác nhận |
|---|---|---|
| **Thêm mới** | Hợp lệ, mã SV chưa có trong CSDL | được thêm |
| **Đã có** | Mã SV đã tồn tại | bỏ qua |
| **Trùng trong tệp** | Mã SV lặp lại ở dòng trước trong chính tệp này | bỏ qua, giữ dòng đầu |
| **Lỗi** | Sai định dạng (tên, mã SV, ngày) | bỏ qua, nêu lý do |

## Ràng buộc

- Cột bắt buộc: `ho_ten`, `ma_sinh_vien`, `ngay_tham_gia`. Thiếu cột nào thì **từ chối cả
  tệp** ngay bước xem trước — đây là lỗi của tệp, không phải của một dòng.
- Luật kiểm từng trường phải **dùng lại đúng luật của `create_member`**
  (`app/services/members.py:59-91`), không chép lại: tên ít nhất 2 ký tự, mã SV đúng khuôn
  dạng, ngày ISO `YYYY-MM-DD` và không ở tương lai.
- Câu SQL chỉ nằm trong `app/services/`.
- `require_role(user, ROLE_TREASURER)` cho cả hai bước.
- Lỗi nghiệp vụ ném lớp kế thừa `ValueError`.
- Không thêm phụ thuộc mới; dùng module `csv` của Python.
- Không sửa hay xóa kiểm thử nào đang có.

## Tiêu chí hoàn thành

1. Tải tệp hợp lệ → bảng xem trước hiện **đủ bốn nhóm**, mỗi dòng đúng một nhóm.
2. **Không bản ghi nào được ghi vào CSDL ở bước xem trước.**
3. Bấm xác nhận → chỉ nhóm "Thêm mới" được thêm; số lượng báo đúng.
4. Nạp **lại cùng tệp đó** lần hai → toàn bộ vào nhóm "Đã có", **không thêm ai**.
5. Tệp thiếu cột bắt buộc → từ chối cả tệp, nêu tên cột thiếu, không nhập gì.
6. Dòng sai định dạng → vào nhóm "Lỗi" kèm lý do đọc được, **không chặn** các dòng hợp lệ khác.
7. Mã SV lặp trong cùng tệp → dòng đầu vào "Thêm mới", dòng sau vào "Trùng trong tệp".
8. Mã SV so khớp **không phân biệt hoa thường** và bỏ khoảng trắng thừa, giống `create_member`.
9. Thành viên thường mở trang nhận **403**.
10. Tệp rỗng hoặc chỉ có dòng tiêu đề → báo rõ, không lỗi 500.

## Cách kiểm chứng

- `pytest` — xanh toàn bộ, gồm kiểm thử mới cho tiêu chí 1–8 và 10.
- Tiêu chí 2 kiểm bằng cách đếm số thành viên trước và sau khi gọi xem trước — phải bằng nhau.
- Tiêu chí 4 kiểm bằng cách gọi nhập hai lần với cùng nội dung, lần hai `đã thêm == 0`.
- Tiêu chí 8 kiểm bằng tệp có `sv2024001` chữ thường trong khi CSDL có `SV2024001`.
- Tiêu chí 9 kiểm bằng `member_client`, khẳng định `403`.
- Tiêu chí 1, 3 kiểm thêm bằng mắt: tải một tệp mẫu có đủ bốn nhóm.
