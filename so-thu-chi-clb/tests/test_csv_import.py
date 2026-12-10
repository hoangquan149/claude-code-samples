"""Kiểm thử cho chức năng nhập thành viên từ tệp CSV.

Viết trước mã nguồn, theo đặc tả bang-chung/4.2/01-dac-ta.md.
"""

from app.services.csv_import import import_members, parse_members_csv
from app.services.members import list_members

TIEU_DE = "ho_ten,ma_sinh_vien,ngay_tham_gia\n"


def _nhom(ket_qua, ma):
    """Nhóm mà một mã sinh viên rơi vào, để phép so đọc được bằng mắt."""
    for dong in ket_qua["rows"]:
        if dong["ma_sinh_vien"] == ma:
            return dong["nhom"]
    return None


def test_phan_loai_du_bon_nhom_trong_mot_lan_doc(conn, make_member):
    """Một tệp bẩn thật: hợp lệ, đã có, trùng trong tệp, và sai định dạng."""
    make_member("Nguyễn Văn An", student_code="SV2026001")
    text = TIEU_DE + "\n".join(
        [
            "Trần Thị Bình,SV2026002,2026-09-01",   # them_moi
            "Nguyễn Văn An,SV2026001,2026-09-01",   # da_co
            "Lê Văn Cường,SV2026002,2026-09-01",    # trung_trong_tep
            "X,SV2026003,2026-09-01",               # loi: ho ten qua ngan
            "Đỗ Gia Huy,SAI-MA,2026-09-01",         # loi: ma sai dinh dang
        ]
    )

    ket_qua = parse_members_csv(text, conn)

    assert ket_qua["error"] is None
    assert _nhom(ket_qua, "SV2026002") == "them_moi"
    assert _nhom(ket_qua, "SV2026001") == "da_co"
    assert [d["nhom"] for d in ket_qua["rows"]][2] == "trung_trong_tep"
    assert [d["nhom"] for d in ket_qua["rows"]][3] == "loi"
    assert [d["nhom"] for d in ket_qua["rows"]][4] == "loi"


def test_xem_truoc_khong_ghi_co_so_du_lieu(conn):
    """parse chỉ đọc. Không ai được thêm trước khi thủ quỹ xác nhận."""
    truoc = len(list_members(conn))
    parse_members_csv(TIEU_DE + "Trần Thị Bình,SV2026002,2026-09-01", conn)
    assert len(list_members(conn)) == truoc


def test_thieu_cot_bat_buoc_thi_tu_choi_ca_tep(conn):
    """Thiếu cột là lỗi của tệp, không phải của một dòng."""
    ket_qua = parse_members_csv("ho_ten,ma_sinh_vien\nTrần Thị Bình,SV2026002", conn)

    assert ket_qua["error"] is not None
    assert "ngay_tham_gia" in ket_qua["error"]
    assert ket_qua["rows"] == []


def test_thu_tu_cot_tuy_y_va_bo_qua_cot_thua(conn):
    """Bảng tính đăng ký hay kèm cột thừa và sắp lại thứ tự."""
    text = (
        "stt,ma_sinh_vien,lop,ho_ten,ngay_tham_gia,so_dien_thoai\n"
        "1,SV2026002,CNTT1,Trần Thị Bình,2026-09-01,0900000000\n"
    )
    ket_qua = parse_members_csv(text, conn)

    assert ket_qua["error"] is None
    assert _nhom(ket_qua, "SV2026002") == "them_moi"
    assert ket_qua["rows"][0]["ho_ten"] == "Trần Thị Bình"


def test_chi_them_dong_hop_le(conn, make_member):
    """Dòng lỗi và dòng đã có không bao giờ được vào cơ sở dữ liệu."""
    make_member("Nguyễn Văn An", student_code="SV2026001")
    text = TIEU_DE + "\n".join(
        [
            "Trần Thị Bình,SV2026002,2026-09-01",
            "Nguyễn Văn An,SV2026001,2026-09-01",
            "X,SV2026003,2026-09-01",
        ]
    )
    ket_qua = parse_members_csv(text, conn)

    tom_tat = import_members(conn, ket_qua["rows"])

    assert tom_tat["da_them"] == 1
    ma_trong_so = {m.student_code for m in list_members(conn)}
    assert ma_trong_so == {"SV2026001", "SV2026002"}


def test_nhap_lai_cung_tep_lan_hai_khong_thay_doi_gi(conn):
    """Chốt của đặc tả: nhập lại được, và lần hai là thao tác rỗng."""
    text = TIEU_DE + "Trần Thị Bình,SV2026002,2026-09-01"

    import_members(conn, parse_members_csv(text, conn)["rows"])
    sau_lan_mot = [(m.id, m.full_name, m.student_code) for m in list_members(conn)]

    lan_hai = parse_members_csv(text, conn)
    tom_tat = import_members(conn, lan_hai["rows"])

    assert _nhom(lan_hai, "SV2026002") == "da_co"
    assert tom_tat["da_them"] == 0
    assert [(m.id, m.full_name, m.student_code) for m in list_members(conn)] == sau_lan_mot


# --- Ba trang: tải lên, xem trước, xác nhận ---

TEP_MAU = TIEU_DE + "\n".join(
    [
        "Trần Thị Bình,SV2026002,2026-09-01",
        "X,SV2026003,2026-09-01",
    ]
)


def _tai_len(client, text=TEP_MAU):
    return client.post(
        "/members/import/preview",
        files={"file": ("danh-sach.csv", text.encode("utf-8"), "text/csv")},
    )


def test_thanh_vien_thuong_khong_mo_duoc_trang_nhap(member_client):
    assert member_client.get("/members/import").status_code == 403


def test_thanh_vien_thuong_khong_xac_nhan_duoc(member_client, conn):
    response = member_client.post(
        "/members/import/confirm", data={"noi_dung": TEP_MAU}, follow_redirects=False
    )
    assert response.status_code == 403
    assert list_members(conn) == []


def test_trang_import_khong_bi_route_member_id_nuot(treasurer_client):
    """/members/import phải là trang nhập, không phải chi tiết thành viên id='import'."""
    response = treasurer_client.get("/members/import")
    assert response.status_code == 200
    assert "CSV" in response.text


def test_xem_truoc_hien_ca_dong_loi_va_chua_them_ai(treasurer_client, conn):
    response = _tai_len(treasurer_client)

    assert response.status_code == 200
    assert "Trần Thị Bình" in response.text
    assert "Họ tên phải có ít nhất 2 ký tự." in response.text
    assert list_members(conn) == []


def test_tep_thieu_cot_bi_tu_choi(treasurer_client, conn):
    response = _tai_len(treasurer_client, "ho_ten,ma_sinh_vien\nTrần Thị Bình,SV2026002")

    assert response.status_code == 400
    assert "ngay_tham_gia" in response.text
    assert list_members(conn) == []


def test_xac_nhan_thi_them_dung_dong_hop_le(treasurer_client, conn):
    response = treasurer_client.post(
        "/members/import/confirm", data={"noi_dung": TEP_MAU}, follow_redirects=False
    )

    assert response.status_code == 303
    assert [m.student_code for m in list_members(conn)] == ["SV2026002"]
