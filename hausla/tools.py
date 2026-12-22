"""Calculators: wage gap, maternity leave dates, savings goal, Sukanya Samriddhi, loan EMI, budget."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta

# PLFS calendar year 2025 (MoSPI, released 2026): average earnings by sex.
# Regular wage and self-employed are per month; casual labour is per day.
PLFS_YEAR = "2025"
PLFS_SOURCE = "Periodic Labour Force Survey 2025, Ministry of Statistics and Programme Implementation"
PAY = {
    "regular": {"men": 24217, "women": 18353, "unit": "month"},
    "self": {"men": 17914, "women": 6374, "unit": "month"},
    "casual": {"men": 455, "women": 315, "unit": "day"},
}


@dataclass
class WageResult:
    kind: str
    unit: str
    men: int
    women: int
    national_gap: float  # % women earn less than men, nationally
    yours: float | None
    vs_men: float | None  # your pay as % of the average man's
    vs_women: float | None
    lost_per_year: int  # what the national gap costs a woman over a year at the men's average


def wage_gap(kind: str, your_pay: float | None = None) -> WageResult:
    row = PAY[kind]
    men, women = row["men"], row["women"]
    gap = round((men - women) / men * 100, 1)
    periods = 12 if row["unit"] == "month" else 300  # roughly 300 working days a year for daily wages
    yours = float(your_pay) if your_pay and your_pay > 0 else None
    return WageResult(kind=kind, unit=row["unit"], men=men, women=women, national_gap=gap, yours=yours,
                      vs_men=round(yours / men * 100, 1) if yours else None,
                      vs_women=round(yours / women * 100, 1) if yours else None,
                      lost_per_year=int((men - women) * periods))


# ------------------------------------------------------------------ maternity (Code on Social Security, 2020)
LEAVE_WEEKS = 26
BEFORE_WEEKS_MAX = 8
ADOPTION_WEEKS = 12
MIN_DAYS_WORKED = 80


@dataclass
class LeavePlan:
    start: date
    end: date
    back_to_work: date
    weeks: int
    weeks_before: int
    eligible: bool


def maternity_plan(due: date, weeks_before: int = 8, days_worked: int = 80, adoption: bool = False) -> LeavePlan:
    weeks = ADOPTION_WEEKS if adoption else LEAVE_WEEKS
    before = 0 if adoption else max(0, min(BEFORE_WEEKS_MAX, int(weeks_before)))
    start = due - timedelta(weeks=before)
    end = start + timedelta(weeks=weeks) - timedelta(days=1)
    return LeavePlan(start=start, end=end, back_to_work=end + timedelta(days=1), weeks=weeks, weeks_before=before,
                     eligible=adoption or days_worked >= MIN_DAYS_WORKED)


# ------------------------------------------------------------------ savings
def monthly_saving_needed(goal: float, months: int, annual_rate: float = 0.0, already: float = 0.0) -> int:
    """Amount to save each month to reach `goal` in `months`, with monthly compounding."""
    months = max(1, int(months))
    r = annual_rate / 100 / 12
    grown = already * (1 + r) ** months
    left = max(0.0, goal - grown)
    if r == 0:
        return math.ceil(left / months)
    return math.ceil(left * r / ((1 + r) ** months - 1))


def ssy_projection(yearly: float, girl_age: int, rate: float = 8.2) -> dict:
    """Sukanya Samriddhi: deposits for 15 years from opening, maturity 21 years after opening,
    interest compounded yearly. Yearly deposit is capped at ₹1.5 lakh and must be at least ₹250."""
    yearly = max(250.0, min(150000.0, float(yearly)))
    balance, deposited = 0.0, 0.0
    for year in range(21):
        if year < 15:
            balance += yearly
            deposited += yearly
        balance *= 1 + rate / 100
    return {"yearly": int(yearly), "deposited": int(deposited), "maturity": int(round(balance)),
            "interest": int(round(balance - deposited)), "maturity_age": int(girl_age) + 21, "rate": rate}


def emi(principal: float, annual_rate: float, months: int) -> dict:
    months = max(1, int(months))
    r = annual_rate / 100 / 12
    pay = principal / months if r == 0 else principal * r * (1 + r) ** months / ((1 + r) ** months - 1)
    total = pay * months
    return {"emi": int(round(pay)), "total": int(round(total)), "interest": int(round(total - principal))}


def budget_summary(income: float, spends: dict[str, float]) -> dict:
    spent = sum(max(0.0, float(v or 0)) for v in spends.values())
    saving = float(spends.get("savings", 0) or 0)
    left = income - spent
    return {"income": int(income), "spent": int(spent), "left": int(left),
            "saving_pct": round(saving / income * 100, 1) if income else 0.0,
            "biggest": max(((k, v) for k, v in spends.items() if k != "savings" and v), key=lambda x: x[1], default=(None, 0))[0]}
