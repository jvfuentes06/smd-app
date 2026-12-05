from datetime import date
from decimal import Decimal

from ledger import reports
from ledger.models import Transaction


def make(account, amount, category="misc", day="2026-01-15"):
    return Transaction(
        date=date.fromisoformat(day),
        account=account,
        description="test",
        category=category,
        amount=Decimal(amount),
    )


TRANSACTIONS = [
    make("checking", "2000.00", "salary", "2026-01-05"),
    make("checking", "-45.20", "groceries", "2026-01-10"),
    make("checking", "-300.00", "transfer", "2026-01-15"),
    make("savings", "300.00", "transfer", "2026-01-15"),
    make("checking", "-85.45", "restaurants", "2026-02-03"),
    make("checking", "-65.50", "groceries", "2026-02-10"),
]


def test_balances():
    assert reports.balances(TRANSACTIONS) == {
        "checking": Decimal("1503.85"),
        "savings": Decimal("300.00"),
    }


def test_balances_of_nothing():
    assert reports.balances([]) == {}


def test_is_spending():
    assert reports.is_spending(make("checking", "-10.00", "groceries"))
    assert not reports.is_spending(make("checking", "10.00", "salary"))
    assert not reports.is_spending(make("checking", "-300.00", "transfer"))


def test_spending_by_category():
    spending = reports.spending_by_category(TRANSACTIONS)
    assert spending == {
        "groceries": Decimal("110.70"),
        "restaurants": Decimal("85.45"),
    }
    assert list(spending) == ["groceries", "restaurants"]  # largest first


def test_net_by_month():
    assert reports.net_by_month(TRANSACTIONS) == {
        "2026-01": Decimal("1954.80"),
        "2026-02": Decimal("-150.95"),
    }
