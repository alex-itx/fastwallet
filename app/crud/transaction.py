from typing import Sequence
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.transaction import Transaction


def list_transactions_by_user(
    db: Session,
    *,
    user_id: int,
    limit: int = 50,
    offset: int = 0,
) -> Sequence[Transaction]:
    """
    Возвращает транзакции кошелька пользователя по дате (новые сначала).
    """
    stmt = (
        select(Transaction)
        .join_from(Transaction, Transaction.wallet)
        .where(Transaction.wallet.has(user_id=user_id))
        .order_by(Transaction.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return db.execute(stmt).scalars().all()
