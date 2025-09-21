from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.wallet import Wallet
from app.models.transaction import Transaction, TransactionType


def _quantize_money(value: Decimal) -> Decimal:
    """
    Приводит значение денег к 2 знакам после запятой
    с банковским округлением (0.5 -> 1).
    """
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def get_wallet_by_user_id(db: Session, user_id: int) -> Wallet | None:
    """
    Возвращает кошелёк по идентификатору пользователя.
    """
    stmt = select(Wallet).where(Wallet.user_id == user_id)
    return db.execute(stmt).scalar_one_or_none()


def deposit(db: Session, *, user_id: int, amount: Decimal, description: str | None) -> tuple[Wallet, Transaction]:
    """
    Пополнение кошелька.
    Операция выполняется под блокировкой строки кошелька.
    """
    # Блокируем строку кошелька до конца транзакции.
    stmt = select(Wallet).where(Wallet.user_id == user_id).with_for_update()
    wallet = db.execute(stmt).scalar_one_or_none()
    if not wallet:
        raise ValueError("wallet_not_found")

    amt = _quantize_money(amount)
    if amt <= 0:
        raise ValueError("amount_must_be_positive")

    # Обновляем баланс и создаём транзакцию.
    wallet.balance = _quantize_money(Decimal(wallet.balance) + amt)
    tx = Transaction(wallet_id=wallet.id, type=TransactionType.DEPOSIT, amount=amt, description=description)
    db.add(tx)

    # Гарантируем, что БД сгенерирует первичный ключ до формирования ответа
    db.flush()

    return wallet, tx


def withdraw(db: Session, *, user_id: int, amount: Decimal, description: str | None) -> tuple[Wallet, Transaction]:
    """
    Списание с кошелька.
    Проверяет достаточность средств под блокировкой.
    """
    stmt = select(Wallet).where(Wallet.user_id == user_id).with_for_update()
    wallet = db.execute(stmt).scalar_one_or_none()
    if not wallet:
        raise ValueError("wallet_not_found")

    amt = _quantize_money(amount)
    if amt <= 0:
        raise ValueError("amount_must_be_positive")

    new_balance = _quantize_money(Decimal(wallet.balance) - amt)
    if new_balance < Decimal("0.00"):
        raise ValueError("insufficient_funds")

    wallet.balance = new_balance
    tx = Transaction(wallet_id=wallet.id, type=TransactionType.WITHDRAW, amount=amt, description=description)
    db.add(tx)

    db.flush()

    return wallet, tx
