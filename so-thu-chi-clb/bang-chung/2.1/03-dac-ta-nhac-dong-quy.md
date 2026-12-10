# Đặc tả — Nhắc thành viên chưa đóng quỹ

## Mục tiêu

Thủ quỹ biết **ai còn nợ, nợ những tháng nào, tổng bao nhiêu** trong một trang, và có sẵn
tin nhắn để gửi cho từng người mà không phải tự gõ lại.

## Giả định đã chốt

| Câu | Chốt | Vì sao |
|---|---|---|
| Nợ tính từ tháng nào | **Từ `joined_on` của từng người** | Người vào tháng 9 không nên bị tính nợ tháng 1. Dữ liệu `joined_on` đã có sẵn trong bảng `members`. |
| Người đã rời CLB | **Không hiện** | Nhắc nợ người đã nghỉ là việc khó xử, và danh sách này dùng để gửi tin nhắn. |

Hệ quả: khoản nợ cũ của người đã rời sẽ **không được theo dõi ở đâu cả**. Chấp nhận trong
phạm vi này; nếu sau cần thì làm một trang riêng.

## Hiện trạng — hai chỗ không khớp với quyết định trên

`unpaid_members` (`app/services/reports.py:79-93`) nhận **một** `dues_month` và trả về mọi
thành viên chưa đóng tháng đó. Hai vấn đề:

1. **Không lọc trạng thái.** Câu SQL `SELECT m.* FROM members m WHERE NOT EXISTS (...)`
   không có điều kiện nào về `status`, nên người đã `MEMBER_LEFT` **vẫn hiện**.
2. **Không xét `joined_on`.** Người mới vào tháng trước vẫn bị tính là nợ những tháng trước
   khi họ gia nhập.

Cả hai phải sửa, nếu không con số "nợ mấy tháng" sẽ sai ngay từ đầu.

## Phạm vi

**Làm:** hàm service mới tổng hợp nợ nhiều tháng cho từng người đang sinh hoạt; trang hiển
thị danh sách kèm số tháng nợ, tổng tiền và tin nhắn soạn sẵn; nút sao chép tin nhắn.

**Không làm:** không tự gửi tin nhắn hay email; không tích hợp Zalo/SMS; không thêm trạng
thái mới cho thành viên; không sửa trang `/reports/unpaid` đang có — làm trang mới.

## Chia thành nhiệm vụ nhỏ

- **NV1 — Hàm tổng hợp nợ.** `unpaid_summary(conn, upto_month)` trả về mỗi người đang sinh
  hoạt kèm danh sách tháng nợ và tổng tiền. Chỉ hàm service và kiểm thử, chưa có giao diện.
- **NV2 — Trang hiển thị.** Route + template, chỉ thủ quỹ xem được.
- **NV3 — Tin nhắn soạn sẵn.** Sinh nội dung tin nhắn và nút sao chép.

NV1 tách riêng vì phần dễ sai là **logic khoảng tháng**, mà phần đó kiểm bằng `pytest` nhanh
hơn nhiều so với bấm trên giao diện.

## Ràng buộc

- Tiền là **số nguyên VND**, không `float`. Mức quỹ `MONTHLY_DUES = 50_000` (`app/config.py:12`).
- Tháng là khóa chuỗi `YYYY-MM`; so sánh tháng là so sánh chuỗi.
- Câu SQL chỉ nằm trong `app/services/`.
- `require_role(user, ROLE_TREASURER)` cho trang mới.
- Lỗi nghiệp vụ ném lớp kế thừa `ValueError`.
- Không sửa hay xóa kiểm thử nào đang có.

## Tiêu chí hoàn thành

1. Chỉ thành viên `MEMBER_ACTIVE` xuất hiện; người `MEMBER_LEFT` **không** có trong kết quả.
2. Một người chỉ bị tính nợ những tháng **từ tháng chứa `joined_on` trở đi**.
3. Người vào CLB giữa tháng vẫn bị tính nợ **cả tháng đó** (không chia theo ngày).
4. Tổng nợ của một người `== số tháng nợ × 50.000`, và là `int`.
5. Người đã đóng đủ **không** xuất hiện trong danh sách.
6. Danh sách sắp theo tổng nợ giảm dần; bằng nhau thì theo tên.
7. Tin nhắn soạn sẵn có tên người, các tháng nợ và tổng tiền đã định dạng.
8. Thành viên thường mở trang nhận **403**.
9. Không có `conn.execute` nào nằm ngoài `app/services/`.

## Cách kiểm chứng

- `pytest` — xanh toàn bộ, gồm kiểm thử mới cho tiêu chí 1–6.
- Tiêu chí 1 kiểm bằng một thành viên đã đặt `status = MEMBER_LEFT`, khẳng định không có
  trong kết quả.
- Tiêu chí 2–3 kiểm bằng người có `joined_on` giữa kỳ, đối chiếu đúng danh sách tháng.
- Tiêu chí 4 kiểm bằng một người nợ 3 tháng, khẳng định bằng `150_000`.
- Tiêu chí 9 kiểm bằng `grep -rn "conn.execute" app/routes/` — phải không có kết quả.
- Tiêu chí 7 kiểm bằng mắt trên dữ liệu mẫu (`python -m scripts.seed`).
