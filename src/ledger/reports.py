"""Calculations over transactions. They only compute: no printing, no files."""

from collections import defaultdict
from decimal import Decimal


def balance_by_account(transactions):
    """Adds up the amounts of each account."""
    totals = defaultdict(Decimal)
    for t in transactions:
        totals[t.account] += t.amount
    return dict(totals)


def spending_by_category(transactions):
    """Adds up the spending of each category, biggest spending first.

    Transfers between accounts are not spending, and income is not either.
    """
    totals = defaultdict(Decimal)
    for t in transactions:
        if t.amount < 0 and t.category != "transfer":
            totals[t.category] += t.amount
    return dict(sorted(totals.items(), key=lambda item: item[1]))


def monthly_totals(transactions):
    """For each month ('YYYY-MM'), returns (income, spending). Transfers are ignored."""
    months = defaultdict(lambda: [Decimal(0), Decimal(0)])
    for t in transactions:
        if t.category == "transfer":
            continue
        month = f"{t.date.year:04d}-{t.date.month:02d}"
        months[month][0 if t.amount > 0 else 1] += t.amount
    return {m: (v[0], v[1]) for m, v in sorted(months.items())}
