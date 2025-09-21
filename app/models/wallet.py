from datetime import datetime
from sqlalchemy import ForeignKey, String, Numeric, CheckConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Wallet(Base):
    """
    Кошелёк пользователя.

    Храним баланс с фиксированной точностью (Numeric), валюту и ссылки на пользователя.
    Ограничение CHECK предотвращает отрицательный баланс на уровне БД.
    """
    __tablename__ = "wallets"
    __table_args__ = (
        CheckConstraint("balance >= 0", name="ck_wallet_balance_non_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    # Денежные значения — через Numeric с нужной точностью (например, 20,2).
    balance: Mapped[float] = mapped_column(Numeric(20, 2), nullable=False, server_default="0.00")
    currency: Mapped[str] = mapped_column(String(3), nullable=False, server_default="RUB")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now(), nullable=False)

    # Обратная связь с пользователем и транзакциями.
    user: Mapped["User"] = relationship(back_populates="wallet")
    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="wallet",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="Transaction.created_at.desc()",
    )
