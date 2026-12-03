"""Command line interface: parses arguments and prints. No calculations here."""

import argparse

from rich.console import Console

from ledger import reports, storage

console = Console()


def main():
    parser = argparse.ArgumentParser(prog="ledger", description=__doc__)
    parser.add_argument("command", choices=["balance", "spending", "months"])
    parser.add_argument("file", nargs="?", default="data/transactions.csv")
    args = parser.parse_args()

    transactions = storage.read_transactions(args.file)
    if args.command == "balance":
        for account, total in reports.balance_by_account(transactions).items():
            console.print(f"{account:<10} {total:>10}")
    elif args.command == "spending":
        for category, total in reports.spending_by_category(transactions).items():
            console.print(f"{category:<14} {total:>10}")
    else:
        console.print(f"{'month':<8} {'income':>10} {'spending':>10}")
        for month, (income, spending) in reports.monthly_totals(transactions).items():
            console.print(f"{month:<8} {income:>10} {spending:>10}")
