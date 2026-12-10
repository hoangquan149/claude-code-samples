"""ISSUE-002: báo cáo tháng thiếu tiền so với trang Khoản thu.

Phiếu: docs/issues/ISSUE-002.md
Ngày viết sẵn (2026-10), không dùng date.today() để kiểm thử không chập chờn theo ngày chạy.
Tháng 10/2026 có 31 ngày.
"""

from app.services import ledger
from app.services.reports import monthly_report


def test_income_on_last_day_of_month_is_in_report(conn, make_member, pay_dues):
    giua_thang = make_member("Nguyễn Văn An")
    ngay_cuoi = make_member("Lê Minh Khang")

    pay_dues(giua_thang.id, "2026-10", "2026-10-15", amount=300_000)
    pay_dues(ngay_cuoi.id, "2026-10", "2026-10-31", amount=500_000)

    report = monthly_report(conn, 2026, 10)

    # Đối chứng dương: khoản giữa tháng vào được báo cáo (vế này đang đúng).
    assert "2026-10-15" in [i.received_on for i in report["incomes"]]

    # DÒNG TÁI HIỆN LỖI: khoản đúng ngày cuối tháng đang bị loại khỏi báo cáo.
    assert "2026-10-31" in [i.received_on for i in report["incomes"]]

    # Tổng thu phải bằng tổng ở trang Khoản thu của cùng tháng.
    # Assert giá trị cụ thể, không assert len(), để không thành kiểm thử rỗng.
    assert report["total_income"] == 800_000


def test_expense_on_last_day_of_month_is_in_report(conn):
    """Phiếu nói tổng chi cũng thấp hơn thực tế: lỗi biên tháng ăn cả hai vế."""
    ledger.create_expense(
        conn,
        spent_on="2026-10-20",
        amount=120_000,
        category="Nước uống",
        description="Khoản giữa tháng",
        created_by="thuquy",
    )
    ledger.create_expense(
        conn,
        spent_on="2026-10-31",
        amount=200_000,
        category="Sự kiện",
        description="Khoản ngày cuối tháng",
        created_by="thuquy",
    )

    report = monthly_report(conn, 2026, 10)

    # Đối chứng dương.
    assert "2026-10-20" in [e.spent_on for e in report["expenses"]]
    # DÒNG TÁI HIỆN LỖI.
    assert "2026-10-31" in [e.spent_on for e in report["expenses"]]
    assert report["total_expense"] == 320_000


def test_cancelled_expense_still_excluded_from_report(conn):
    """Bản sửa biên tháng không được kéo khoản ĐÃ HỦY vào báo cáo."""
    dropped = ledger.create_expense(
        conn,
        spent_on="2026-10-31",
        amount=999_000,
        category="Sự kiện",
        description="Khoản đã hủy ngày cuối tháng",
        created_by="thuquy",
    )
    ledger.cancel_expense(conn, dropped.id, note="Hoãn chuyến đi")

    report = monthly_report(conn, 2026, 10)

    assert report["total_expense"] == 0
    assert report["expenses"] == []
