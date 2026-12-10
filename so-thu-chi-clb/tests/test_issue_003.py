"""ISSUE-003: tìm thành viên theo tên không ra người cần tìm.

Phiếu: docs/issues/ISSUE-003.md
Ba kết quả mong đợi trong phiếu, mỗi cái một assert.
"""

from app.services.members import search_members


def _ma_sv(members):
    return [m.student_code for m in members]


def test_search_is_case_insensitive_for_name(conn, make_member):
    make_member("Nguyễn Văn An", student_code="SV2023001")
    # Ba cái tên phiếu nói "ra nhầm": đều chứa "an" chữ thường thật.
    make_member("Trần Thanh Hương", student_code="SV2023002")
    make_member("Phạm Thu Trang", student_code="SV2023003")

    # Đối chứng dương: gõ đúng hoa thường thì hiện đã ra.
    # Bản sửa không được làm hỏng trường hợp đang chạy được.
    assert "SV2023001" in _ma_sv(search_members(conn, "An"))

    # DÒNG TÁI HIỆN LỖI: gõ chữ thường trên điện thoại thì phải ra cùng người đó.
    ket_qua = _ma_sv(search_members(conn, "an"))
    assert "SV2023001" in ket_qua
    # Ba người kia vẫn phải còn: bản sửa là nới rộng, không phải thu hẹp.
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
