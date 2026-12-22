from datetime import date

from hausla import tools


def test_wage_gap_from_plfs():
    r = tools.wage_gap("regular", 20000)
    assert (r.men, r.women) == (24217, 18353)
    assert r.national_gap == 24.2
    assert r.vs_men == 82.6
    assert tools.wage_gap("casual").unit == "day"
    assert tools.wage_gap("self").national_gap > 60


def test_maternity_plan():
    p = tools.maternity_plan(date(2027, 3, 1))
    assert p.start == date(2027, 1, 4) and p.weeks == 26 and p.eligible
    assert (p.end - p.start).days == 26 * 7 - 1
    a = tools.maternity_plan(date(2027, 3, 1), adoption=True, days_worked=10)
    assert a.weeks == 12 and a.weeks_before == 0 and a.eligible
    assert not tools.maternity_plan(date(2027, 3, 1), days_worked=79).eligible
    assert tools.maternity_plan(date(2027, 3, 1), weeks_before=20).weeks_before == 8


def test_savings_and_loans():
    assert tools.monthly_saving_needed(12000, 12) == 1000
    assert tools.monthly_saving_needed(12000, 12, 6) < 1000
    assert tools.monthly_saving_needed(1000, 12, already=5000) == 0
    s = tools.ssy_projection(12000, 2)
    assert s["deposited"] == 180000 and s["maturity"] == 574570 and s["maturity_age"] == 23
    assert tools.ssy_projection(10, 0)["yearly"] == 250
    assert tools.ssy_projection(10**7, 0)["yearly"] == 150000
    e = tools.emi(100000, 12, 12)
    assert e["emi"] == 8885 and e["interest"] == 6619
    assert tools.emi(1200, 0, 12)["emi"] == 100


def test_budget():
    b = tools.budget_summary(20000, {"food": 8000, "rent": 6000, "savings": 2000})
    assert b["left"] == 4000 and b["saving_pct"] == 10.0 and b["biggest"] == "food"
    assert tools.budget_summary(0, {})["saving_pct"] == 0.0
