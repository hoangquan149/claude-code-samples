"""Nhập danh sách thành viên từ tệp CSV xuất ra từ bảng tính đăng ký.

Khung rỗng: kiểm thử ở tests/test_csv_import.py phải đỏ vì AssertionError,
không phải vì ImportError. Phần cài đặt đến ở commit sau.
"""

import sqlite3


def parse_members_csv(text: str, conn: sqlite3.Connection) -> dict:
    """Đọc tệp CSV, phân loại từng dòng. Không ghi cơ sở dữ liệu."""
    return {"rows": [], "error": None}


def import_members(conn: sqlite3.Connection, rows: list[dict]) -> dict:
    """Thêm các dòng thuộc nhóm them_moi."""
    return {"da_them": 0}
