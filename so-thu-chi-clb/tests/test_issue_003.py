"""ISSUE-003: tìm thành viên theo tên không ra người cần tìm.

Phiếu: docs/issues/ISSUE-003.md
Ba kết quả mong đợi trong phiếu, mỗi cái một assert.
"""

from app.services.members import search_members


def _ma_sv(members):
    return [m.student_code for m in members]


def test_search_is_case_insensitive_for_name(conn, make_member):
    """Đúng ba cái tên phiếu nêu đích danh ở mục "Kết quả mong đợi".

    Sửa ở bài 4.1, mục 8: bản cũ thay hai trong ba tên của phiếu bằng
    "Phạm Thu Trang" và giữ "Trần Thanh Hương" — hai cái tên có "an" CHỮ
    THƯỜNG, tức là trường hợp vốn đã chạy đúng từ đầu. Làm vậy là tự hạ độ
    khó: kiểm thử không còn bám vào điều phiếu thật sự mô tả.

    Cả ba tên dưới đây đều có chữ A HOA ở đúng chỗ ("Văn An", "An Khánh",
    "Phương Anh"), nên gõ "an" chữ thường đều trượt trước khi sửa.
    """
    make_member("Nguyễn Văn An", student_code="SV2023001")
    make_member("An Khánh Linh", student_code="SV2023002")
    make_member("Ngô Phương Anh", student_code="SV2023003")
    # Người có "an" chữ thường sẵn trong tên ("Thanh"): vốn đã tìm ra được.
    make_member("Trần Thanh Hương", student_code="SV2023004")

    ket_qua = _ma_sv(search_members(conn, "an"))

    # Đối chứng dương: trường hợp vốn đã chạy đúng, bản sửa không được phá.
    assert "SV2023004" in ket_qua

    # DÒNG TÁI HIỆN LỖI: cả ba tên phiếu nêu phải ra khi gõ chữ thường.
    assert "SV2023001" in ket_qua
    assert "SV2023002" in ket_qua
    assert "SV2023003" in ket_qua


def test_search_finds_family_name_typed_in_lowercase(conn, make_member):
    make_member("Nguyễn Văn An", student_code="SV2023001")
    make_member("Trần Thanh Hương", student_code="SV2023002")

    ket_qua = _ma_sv(search_members(conn, "nguyễn"))

    # DÒNG TÁI HIỆN LỖI: phiếu nói gõ "nguyễn" báo không tìm thấy ai.
    assert ket_qua == ["SV2023001"]


def test_search_by_student_code_is_case_insensitive(conn, make_member):
    make_member("Nguyễn Văn An", student_code="SV2023001")

    # Đối chứng dương: gõ đúng chữ hoa thì hiện đã ra.
    assert _ma_sv(search_members(conn, "SV2023001")) == ["SV2023001"]

    # DÒNG TÁI HIỆN LỖI: mã lưu dạng chữ hoa, người dùng gõ chữ thường.
    assert _ma_sv(search_members(conn, "sv2023001")) == ["SV2023001"]


def test_search_with_no_match_returns_empty(conn, make_member):
    """Đối chứng cho phủ định: 'không tìm thấy' phải là không tìm thấy thật,

    chứ không phải vì hàm hỏng trả về danh sách rỗng cho mọi truy vấn.
    """
    make_member("Nguyễn Văn An", student_code="SV2023001")

    assert search_members(conn, "Trần Quốc Toản") == []
    # Cặp đôi: cùng dữ liệu, truy vấn có thật thì phải ra.
    assert _ma_sv(search_members(conn, "Nguyễn")) == ["SV2023001"]
