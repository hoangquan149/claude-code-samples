# Khai báo sử dụng AI — bài 2.3

## Công cụ

Claude Code (Claude Opus 5) trong Claude desktop app, ngày 10/12/2026.
Hai phiên thử nghiệm là hai agent con **cùng mô hình, ngữ cảnh rỗng**, chạy lần lượt.

## Dùng vào việc gì

| Việc | Agent làm |
|---|---|
| **Hoàn thiện `CLAUDE.md`** từ bản nháp bài 1.2 | **có** |
| Dựng thí nghiệm đối chứng (bỏ dòng, chạy, khôi phục) | có |
| **Phiên A và phiên B** — hai agent thực thi nhiệm vụ | **có** |
| **Phân tích và viết `01-doi-chung.md`** | **có** |
| Soạn tệp bằng chứng, thông điệp commit | có |

## Phần tôi tự làm

- Chọn làm bài 2.3 và giao phần thực thi cho agent.
- Ràng buộc đặt ra: hai phiên dùng **đúng một câu giao việc**, chỉ khác nội dung
  `CLAUDE.md`; không commit thay đổi mã nguồn của hai phiên thử; ghi đúng điều quan sát
  được kể cả khi nó ngược với điều mong đợi.

> ⚠️ **PHẦN CHƯA HOÀN TẤT — tự làm trước khi nộp.**
> Đề ghi: *"quy ước không hiển nhiên **bạn đã tự xác nhận trong mã nguồn**"* và *"Bạn tự
> quyết định nội dung CLAUDE.md"*. Nội dung trong `02-claude-md.md` do agent soạn; tôi
> **chưa tự đối chiếu từng dòng với mã nguồn**. Cần kiểm ít nhất các dòng có số hiệu dòng
> (`app/money.py:43`, `app/services/reports.py:25,33,44`, `app/services/members.py:51`,
> `app/services/ledger.py:145`) xem còn đúng không, và bỏ dòng nào bạn thấy không cần.
> **Nộp bài khi dòng cảnh báo này vẫn còn là khai báo không đúng.**

## Đã kiểm chứng bằng cách nào

- **Hai phiên thật sự chỉ khác nhau ở `CLAUDE.md`.** Trước mỗi phiên: `git checkout -- app
  tests CLAUDE.md`, `git status` sạch, `pytest` → 73 passed. Câu giao việc chép nguyên văn
  từ bài thực hành, giống hệt từng chữ.
- **Thí nghiệm bỏ hai dòng chứ không phải một, và điều đó được nói ra**, kèm lý do (dòng thứ
  hai nhắc lại chính quy ước đang thử bỏ) và kèm cái giá phải trả: không tách bạch được tác
  dụng của riêng dòng quy ước tiền. Hạn chế thứ hai — dòng `round_vnd` còn sót phép `//` —
  cũng được ghi, không giấu.
- **Báo cáo ghi kết quả âm.** Điều tôi mong thấy là phiên A dùng `/` còn phiên B dùng `//`.
  Thực tế **cả hai dùng `//`**. `01-doi-chung.md` ghi đúng như vậy và kết luận rằng dòng quy
  ước không chứng minh được tác dụng, thay vì uốn số liệu cho hợp giả thuyết.
- **Không quy kết quá tay.** Khác biệt `round_vnd` giữa hai phiên được ghi là *quan sát*,
  không phải kết luận, vì mỗi nhánh chỉ chạy một lần (n=1).
- **Mã nguồn sạch sau thí nghiệm:** `git status` chỉ còn `bang-chung/`, `pytest` → 73 passed.
  Không commit nào chứa thay đổi của hai phiên thử.
