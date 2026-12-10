from app.services.ledger import cancel_expense, record_donation
from app.services.reports import fund_balance, monthly_report, unpaid_members


def test_monthly_report_page(treasurer_client):
    response = treasurer_client.get("/reports/monthly", params={"month": "2026-03"})
    assert response is not None


def test_member_cannot_see_monthly_report(member_client):
    response = member_client.get("/reports/monthly", params={"month": "2026-03"})
    assert response.status_code == 403


def test_treasurer_sees_monthly_report(treasurer_client, conn):
    record_donation(conn, received_on="2026-03-14", amount=300_000, note="Ủng hộ", created_by="thuquy")
    response = treasurer_client.get("/reports/monthly", params={"month": "2026-03"})
    assert response.status_code == 200
    assert "Báo cáo tháng 2026-03" in response.text
    assert "300.000 đ" in response.text


def test_monthly_report_totals(conn, make_member, pay_dues, add_expense):
    an = make_member("Nguyễn Văn An")
    binh = make_member("Trần Thị Bình")
    pay_dues(an.id, "2026-03", "2026-03-05")
    pay_dues(binh.id, "2026-03", "2026-03-12")
    record_donation(conn, received_on="2026-03-20", amount=200_000, note="", created_by="thuquy")
    add_expense("2026-03-08", 120_000)
    add_expense("2026-03-15", 80_000, "Bút", "Văn phòng phẩm")
    # Entries in neighbouring months must not count.
    record_donation(conn, received_on="2026-02-15", amount=999_000, note="", created_by="thuquy")
    add_expense("2026-04-02", 555_000)

    report = monthly_report(conn, 2026, 3)

    assert report["total_dues"] == 100_000
    assert report["total_donations"] == 200_000
    assert report["total_income"] == 300_000
    assert report["total_expense"] == 200_000
    assert report["net"] == 100_000
    assert report["by_category"] == [("Nước uống", 120_000), ("Văn phòng phẩm", 80_000)]


def test_monthly_report_includes_last_day_of_31_day_month(conn, make_member, pay_dues, add_expense):
    """Tháng 3/2026 có 31 ngày: giao dịch ngày 31 phải nằm trong báo cáo."""
    an = make_member("Nguyễn Văn An")
    pay_dues(an.id, "2026-03", "2026-03-31")
    record_donation(conn, received_on="2026-03-31", amount=150_000, note="", created_by="thuquy")
    add_expense("2026-03-31", 70_000)
    # Ngày đầu tháng sau không được lọt vào báo cáo tháng này.
    record_donation(conn, received_on="2026-04-01", amount=900_000, note="", created_by="thuquy")
    add_expense("2026-04-01", 800_000)

    report = monthly_report(conn, 2026, 3)

    assert [i.received_on for i in report["incomes"]] == ["2026-03-31", "2026-03-31"]
    assert [e.spent_on for e in report["expenses"]] == ["2026-03-31"]
    assert report["total_dues"] == 50_000
    assert report["total_donations"] == 150_000
    assert report["total_income"] == 200_000
    assert report["total_expense"] == 70_000
    assert report["net"] == 130_000


def test_monthly_report_includes_last_day_of_28_day_month(conn, add_expense):
    """Tháng 2/2026 có 28 ngày: giao dịch ngày 28 phải nằm trong báo cáo."""
    record_donation(conn, received_on="2026-02-28", amount=120_000, note="", created_by="thuquy")
    add_expense("2026-02-28", 40_000)
    # Ngày đầu tháng sau không được lọt vào báo cáo tháng này.
    record_donation(conn, received_on="2026-03-01", amount=700_000, note="", created_by="thuquy")
    add_expense("2026-03-01", 600_000)

    report = monthly_report(conn, 2026, 2)

    assert [i.received_on for i in report["incomes"]] == ["2026-02-28"]
    assert [e.spent_on for e in report["expenses"]] == ["2026-02-28"]
    assert report["total_income"] == 120_000
    assert report["total_expense"] == 40_000
    assert report["net"] == 80_000


def test_monthly_report_excludes_first_day_of_next_month(conn, add_expense):
    """Giao dịch ngày đầu tháng sau chỉ thuộc về tháng sau."""
    record_donation(conn, received_on="2026-04-01", amount=900_000, note="", created_by="thuquy")
    add_expense("2026-04-01", 800_000)

    march = monthly_report(conn, 2026, 3)
    assert march["incomes"] == []
    assert march["expenses"] == []
    assert march["total_income"] == 0
    assert march["total_expense"] == 0

    april = monthly_report(conn, 2026, 4)
    assert april["total_income"] == 900_000
    assert april["total_expense"] == 800_000


def test_monthly_report_skips_cancelled_expenses(conn, add_expense):
    add_expense("2026-03-08", 120_000)
    wrong = add_expense("2026-03-09", 1_000_000, "Đặt cọc")
    cancel_expense(conn, wrong.id)
    report = monthly_report(conn, 2026, 3)
    assert report["total_expense"] == 120_000


def test_fund_balance(conn, make_member, pay_dues, add_expense):
    an = make_member("Nguyễn Văn An")
    pay_dues(an.id, "2026-03", "2026-03-05")
    record_donation(conn, received_on="2026-03-20", amount=200_000, note="", created_by="thuquy")
    add_expense("2026-03-08", 120_000)
    add_expense("2026-03-15", 30_000)
    assert fund_balance(conn) == 100_000


def test_unpaid_members(conn, make_member, pay_dues):
    an = make_member("Nguyễn Văn An")
    binh = make_member("Trần Thị Bình")
    pay_dues(an.id, "2026-03", "2026-03-05")
    assert [m.id for m in unpaid_members(conn, "2026-03")] == [binh.id]
    assert {m.id for m in unpaid_members(conn, "2026-04")} == {an.id, binh.id}


def test_unpaid_page(treasurer_client, make_member):
    make_member("Nguyễn Văn An")
    response = treasurer_client.get("/reports/unpaid", params={"month": "2026-03"})
    assert response.status_code == 200
    assert "Nguyễn Văn An" in response.text


def test_dashboard_shows_balance(member_client, conn):
    record_donation(conn, received_on="2026-03-20", amount=200_000, note="", created_by="thuquy")
    response = member_client.get("/")
    assert response.status_code == 200
    assert "200.000 đ" in response.text
