from datetime import datetime
from enum import Enum

from sqlalchemy import ForeignKey, String, Numeric, Enum as PgEnum, func, CheckConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class TransactionType(str, Enum):
    """
    Тип транзакции.
    Используем строковый Enum для читаемости и простого обмена по API.
    """
    DEPOSIT = "deposit"
    WITHDRAW = "withdraw"


class Transaction(Base):
    """
    Транзакция кошелька.

    Важно:
    - amount > 0 (через CHECK);
    - тип транзакции — Enum;
    - индексы по wallet_id и created_at для быстрых выборок.
    """
    __tablename__ = "transactions"
    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_transaction_amount_positive"),
        Index("ix_transactions_wallet_created_at", "wallet_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id", ondelete="CASCADE"), nullable=False, index=True)
    type: Mapped[TransactionType] = mapped_column(PgEnum(TransactionType, name="transaction_type"), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(20, 2), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)

    wallet: Mapped["Wallet"] = relationship(back_populates="transactions")