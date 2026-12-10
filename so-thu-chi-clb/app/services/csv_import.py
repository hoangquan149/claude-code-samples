"""Nhập danh sách thành viên từ tệp CSV xuất ra từ bảng tính đăng ký.

Đặc tả: bang-chung/4.2/01-dac-ta.md.
"""

import csv
import io
import sqlite3

from app.services.members import MemberError, create_member, validate_member_fields

COT_BAT_BUOC = ("ho_ten", "ma_sinh_vien", "ngay_tham_gia")

NHOM_THEM_MOI = "them_moi"
NHOM_DA_CO = "da_co"
NHOM_TRUNG_TRONG_TEP = "trung_trong_tep"
NHOM_LOI = "loi"


def parse_members_csv(text: str, conn: sqlite3.Connection) -> dict:
    """Đọc tệp CSV và phân loại từng dòng. Không ghi cơ sở dữ liệu.

    Trả về {"rows": [...], "error": None | str}. error khác None nghĩa là cả
    tệp bị từ chối; khi đó rows rỗng, vì xem trước không còn ý nghĩa gì.
    """
    reader = csv.DictReader(io.StringIO(text))
    co_san = {(ten or "").strip().lower() for ten in (reader.fieldnames or [])}
    thieu = [ten for ten in COT_BAT_BUOC if ten not in co_san]
    if thieu:
        return {"rows": [], "error": "Tệp thiếu cột bắt buộc: " + ", ".join(thieu) + "."}

    da_co_trong_so = {
        row["student_code"].upper()
        for row in conn.execute("SELECT student_code FROM members").fetchall()
    }
    da_gap_trong_tep: set[str] = set()
    rows = []

    # Bat dau tu 2: dong 1 la tieu de, nen so dong khop voi so dong bang tinh.
    for so_dong, raw in enumerate(reader, start=2):
        sach = {(k or "").strip().lower(): (v or "").strip() for k, v in raw.items()}
        rows.append(
            _phan_loai(
                so_dong=so_dong,
                ho_ten=sach.get("ho_ten", ""),
                ma=sach.get("ma_sinh_vien", "").upper(),
                ngay=sach.get("ngay_tham_gia", ""),
                da_co_trong_so=da_co_trong_so,
                da_gap_trong_tep=da_gap_trong_tep,
            )
        )
    return {"rows": rows, "error": None}


def _phan_loai(
    *,
    so_dong: int,
    ho_ten: str,
    ma: str,
    ngay: str,
    da_co_trong_so: set[str],
    da_gap_trong_tep: set[str],
) -> dict:
    """Xếp một dòng vào đúng một trong bốn nhóm của đặc tả."""
    dong = {
        "so_dong": so_dong,
        "ho_ten": ho_ten,
        "ma_sinh_vien": ma,
        "ngay_tham_gia": ngay,
        "nhom": NHOM_THEM_MOI,
        "ly_do": "",
    }
    try:
        # Dung chung dung bo luat cua create_member, khong chep lai.
        validate_member_fields(ho_ten, ma, ngay)
    except MemberError as exc:
        dong["nhom"], dong["ly_do"] = NHOM_LOI, str(exc)
        return dong

    if ma in da_co_trong_so:
        dong["nhom"] = NHOM_DA_CO
        dong["ly_do"] = f"Mã {ma} đã có trong sổ, giữ nguyên người cũ."
    elif ma in da_gap_trong_tep:
        dong["nhom"] = NHOM_TRUNG_TRONG_TEP
        dong["ly_do"] = f"Mã {ma} đã xuất hiện ở dòng trên trong cùng tệp."
    else:
        da_gap_trong_tep.add(ma)
    return dong


def import_members(conn: sqlite3.Connection, rows: list[dict]) -> dict:
    """Thêm các dòng thuộc nhóm them_moi. Các nhóm khác bị bỏ qua."""
    da_them = 0
    that_bai = []
    for dong in rows:
        if dong["nhom"] != NHOM_THEM_MOI:
            continue
        try:
            create_member(conn, dong["ho_ten"], dong["ma_sinh_vien"], dong["ngay_tham_gia"])
        except MemberError as exc:
            # Co the xay ra neu so thay doi giua luc xem truoc va luc xac nhan.
            that_bai.append({"so_dong": dong["so_dong"], "ly_do": str(exc)})
        else:
            da_them += 1
    return {"da_them": da_them, "that_bai": that_bai}
