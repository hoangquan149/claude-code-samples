"""ISSUE-001: hủy khoản chi rồi mà số dư quỹ vẫn bị trừ.

Phiếu: docs/issues/ISSUE-001.md
Các bước trong phiếu: ghi số dư X -> ghi khoản chi 100.000 -> hủy khoản chi -> số dư phải về X.
"""

from app.services import ledger
from app.services.reports import fund_balance


def test_cancelled_expense_is_added_back_to_fund_balance(conn, make_member, pay_dues):
    member = make_member("Trần Thu Hà")
    pay_dues(member.id, "2026-10", "2026-10-05", amount=500_000)

    balance_before = fund_balance(conn)  # X trong phiếu
    # Đối chứng dương: quỹ có đúng số tiền đã thu, để các phép so dưới có nghĩa.
    assert balance_before == 500_000

    expense = ledger.create_expense(
        conn,
        spent_on="2026-10-10",
        amount=100_000,
        category="Nước uống",
        description="Mua nước họp câu lạc bộ",
        created_by="thuquy",
    )
    # Đối chứng dương (bước 3 của phiếu, hiện đang ĐÚNG):
    # ghi khoản chi thì số dư giảm đúng số tiền đó.
    # Thiếu dòng này thì dòng cuối vẫn đỏ kể cả khi fund_balance trả bừa một hằng số.
    assert fund_balance(conn) == balance_before - 100_000

    ledger.cancel_expense(conn, expense.id, note="Nhập nhầm")

    # DÒNG TÁI HIỆN LỖI (bước 5 của phiếu):
    # khoản chi đã hủy không còn là tiền đã tiêu, số dư phải quay về X.
    assert fund_balance(conn) == balance_before


def test_khoan_chi_page_total_stays_correct(conn):
    """Phiếu nói trang Khoản chi tính ĐÚNG (không tính khoản đã hủy).

    Kiểm vế đang đúng này để bản sửa ISSUE-001 không làm hỏng nó.
    """
    ledger.create_expense(
        conn,
        spent_on="2026-10-10",
        amount=70_000,
        category="Nước uống",
        description="Khoản giữ lại",
        created_by="thuquy",
    )
    dropped = ledger.create_expense(
        conn,
        spent_on="2026-10-11",
        amount=100_000,
        category="Nước uống",
        description="Khoản sẽ hủy",
        created_by="thuquy",
    )
    ledger.cancel_expense(conn, dropped.id, note="Nhập nhầm")

    assert ledger.total_active_expenses(conn) == 70_000
