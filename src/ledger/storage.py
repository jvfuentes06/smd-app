"""Reading transactions from CSV files."""

import csv
from datetime import date
from decimal import Decimal

from ledger.models import Transaction


def read_transactions(file_path):
    """Reads a CSV file and returns one Transaction per row."""
    with open(file_path, newline="") as f:
        return [
            Transaction(
                date=date.fromisoformat(row["date"]),
                account=row["account"],
                description=row["description"],
                category=row["category"],
                amount=Decimal(row["amount"]),
            )
            for row in csv.DictReader(f)
        ]
