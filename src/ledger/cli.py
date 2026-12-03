"""Command line interface: parses arguments and prints. No calculations here."""

import argparse
import datetime
from decimal import Decimal, InvalidOperation

from rich.console import Console
from sqlalchemy.orm import Session

from ledger import db, reports, storage
from ledger.models import Transaction

console = Console()
error_console = Console(stderr=True)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ledger", description=__doc__)
    parser.add_argument("--db", default="ledger.db", help="database file")
    commands = parser.add_subparsers(dest="command", required=True)

    import_cmd = commands.add_parser("import", help="load a CSV file into the database")
    import_cmd.add_argument("file", nargs="?", default="data/transactions.csv")

    add_cmd = commands.add_parser("add", help="add one transaction")
    add_cmd.add_argument("date", help="YYYY-MM-DD")
    add_cmd.add_argument("account")
    add_cmd.add_argument("description")
    add_cmd.add_argument("category")
    add_cmd.add_argument("amount", help="negative for spending, e.g. -12.50")

    commands.add_parser("balance", help="balance of each account")
    commands.add_parser("spending", help="spending by category")
    commands.add_parser("months", help="income and spending by month")
    return parser


def run(args: argparse.Namespace, session: Session) -> None:
    if args.command == "import":
        added = db.import_transactions(session, storage.read_transactions(args.file))
        console.print(f"Imported {added} transactions from {args.file}")
    elif args.command == "add":
        try:
            amount = Decimal(args.amount)
        except InvalidOperation:
            raise ValueError(f"invalid amount: {args.amount}") from None
        transaction = Transaction(
            date=datetime.date.fromisoformat(args.date),
            account=args.account,
            description=args.description,
            category=args.category,
            amount=amount,
        )
        db.add_transaction(session, transaction)
        console.print("Added 1 transaction")
    elif args.command == "balance":
        transactions = db.load_transactions(session)
        for account, total in reports.balance_by_account(transactions).items():
            console.print(f"{account:<10} {total:>10}")
    elif args.command == "spending":
        transactions = db.load_transactions(session)
        for category, total in reports.spending_by_category(transactions).items():
            console.print(f"{category:<14} {total:>10}")
    else:
        transactions = db.load_transactions(session)
        console.print(f"{'month':<8} {'income':>10} {'spending':>10}")
        for month, (income, spending) in reports.monthly_totals(transactions).items():
            console.print(f"{month:<8} {income:>10} {spending:>10}")


def main() -> None:
    args = build_parser().parse_args()
    engine = db.get_engine(args.db)
    try:
        with Session(engine) as session:
            run(args, session)
    except (ValueError, OSError) as error:
        error_console.print(f"error: {error}")
        raise SystemExit(1) from error
