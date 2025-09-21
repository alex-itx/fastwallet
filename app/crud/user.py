# app/crud/user.py
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.wallet import Wallet
from app.core.security import hash_password


def get_user_by_id(db: Session, user_id: int) -> User | None:
    """
    Возвращает пользователя по id.
    """
    return db.get(User, user_id)


def get_user_by_email(db: Session, email: str) -> User | None:
    """
    Возвращает пользователя по email.
    """
    stmt = select(User).where(User.email == email)
    return db.execute(stmt).scalar_one_or_none()


def create_user_with_wallet(
    db: Session,
    *,
    email: str,
    full_name: str | None,
    currency: str = "RUB",
) -> User:
    """
    Создаёт пользователя без пароля и связанный кошелёк.
    Используется роутом /api/users для быстрого демо без аутентификации.
    """
    user = User(email=email, full_name=full_name)  # password_hash остаётся NULL
    db.add(user)
    db.flush()  # получаем user.id

    wallet = Wallet(user_id=user.id, currency=currency)
    db.add(wallet)
    return user


def create_user_with_password_and_wallet(
    db: Session,
    *,
    email: str,
    password: str,
    full_name: str | None,
    currency: str = "RUB",
) -> User:
    """
    Создаёт пользователя с хэшем пароля и связанный кошелёк.
    Используется роутом /api/auth/register.
    """
    user = User(email=email, full_name=full_name, password_hash=hash_password(password))
    db.add(user)
    db.flush()

    wallet = Wallet(user_id=user.id, currency=currency)
    db.add(wallet)
    return user
