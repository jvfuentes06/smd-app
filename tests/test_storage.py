from datetime import date
from decimal import Decimal

import pytest

from ledger import storage

CSV = """date,account,description,category,amount
2026-01-05,checking,Salary,salary,2000.00
2026-01-10,checking,Supermarket,groceries,-45.20
2026-01-15,savings,Transfer in,transfer,300.00
"""


def import_sample(session, tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text(CSV)
    return storage.import_csv(session, path)


def test_import_and_load_round_trip(session, tmp_path):
    assert import_sample(session, tmp_path) == 3
    loaded = storage.load_transactions(session)
    assert [t.amount for t in loaded] == [
        Decimal("2000.00"),
        Decimal("-45.20"),
        Decimal("300.00"),
    ]
    assert [t.account for t in loaded] == ["checking", "checking", "savings"]
    assert all(t.id is not None for t in loaded)


def test_load_with_filters(session, tmp_path):
    import_sample(session, tmp_path)
    assert len(storage.load_transactions(session, account="checking")) == 2
    assert len(storage.load_transactions(session, category="transfer")) == 1
    assert storage.load_transactions(session, account="nope") == []


def test_add_to_unknown_account_fails(session):
    with pytest.raises(ValueError, match="no account"):
        storage.add_transaction(
            session,
            "nope",
            Decimal("-3.20"),
            "restaurants",
            "Coffee",
            date(2026, 1, 1),
        )


def test_add_with_too_many_decimals_fails(session, tmp_path):
    import_sample(session, tmp_path)
    with pytest.raises(ValueError, match="decimals"):
        storage.add_transaction(
            session,
            "checking",
            Decimal("-3.205"),
            "restaurants",
            "Coffee",
            date(2026, 1, 1),
        )
