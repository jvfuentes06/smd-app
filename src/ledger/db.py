"""Storing transactions in a SQLite database with SQLAlchemy."""

import datetime
from decimal import Decimal

from sqlalchemy import ForeignKey, create_engine, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    Session,
    mapped_column,
    relationship,
)

from ledger.models import Transaction


class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)

    transactions: Mapped[list["TransactionRecord"]] = relationship(
        back_populates="account"
    )


class TransactionRecord(Base):
    """A row of the transactions table. The amount is stored in cents (an integer)."""

    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[datetime.date]
    description: Mapped[str]
    category: Mapped[str]
    amount_cents: Mapped[int]
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"))

    account: Mapped[Account] = relationship(back_populates="transactions")


def get_engine(path: str) -> Engine:
    """Opens (and creates, if needed) the database file and its tables."""
    engine = create_engine(f"sqlite:///{path}")
    Base.metadata.create_all(engine)
    return engine


def _to_cents(amount: Decimal) -> int:
    """Converts an amount to cents, refusing fractions of a cent."""
    if not amount.is_finite():
        raise ValueError(f"invalid amount: {amount}")
    cents = amount * 100
    if cents != cents.to_integral_value():
        raise ValueError(f"fractions of a cent are not allowed: {amount}")
    return int(cents)


def create_account(session: Session, name: str) -> Account:
    """Returns the account with this name, creating it if it does not exist yet."""
    account = session.scalar(select(Account).where(Account.name == name))
    if account is None:
        account = Account(name=name)
        session.add(account)
    return account


def add_transaction(session: Session, transaction: Transaction) -> None:
    """Adds one transaction. Raises ValueError if the account does not exist
    or the amount has fractions of a cent."""
    account = session.scalar(select(Account).where(Account.name == transaction.account))
    if account is None:
        raise ValueError(f"unknown account: {transaction.account}")
    cents = _to_cents(transaction.amount)
    session.add(
        TransactionRecord(
            date=transaction.date,
            description=transaction.description,
            category=transaction.category,
            amount_cents=cents,
            account=account,
        )
    )
    session.commit()


def load_transactions(session: Session) -> list[Transaction]:
    """Returns all the stored transactions, oldest first."""
    records = session.scalars(
        select(TransactionRecord).order_by(TransactionRecord.date, TransactionRecord.id)
    )
    return [
        Transaction(
            date=r.date,
            account=r.account.name,
            description=r.description,
            category=r.category,
            amount=Decimal(r.amount_cents).scaleb(-2),
        )
        for r in records
    ]


def import_transactions(session: Session, transactions: list[Transaction]) -> int:
    """Stores transactions, creating their accounts. Rows already in the
    database are skipped, so importing the same file twice adds nothing.
    Returns how many were added."""
    existing = {
        (t.date, t.account, t.description, t.amount) for t in load_transactions(session)
    }
    added = 0
    for t in transactions:
        if (t.date, t.account, t.description, t.amount) in existing:
            continue
        create_account(session, t.account)
        session.flush()
        add_transaction(session, t)
        added += 1
    return added
