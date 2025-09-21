from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import UserCreate, UserOut
from app.schemas.wallet import WalletOut
from app.crud.user import create_user_with_wallet
from app.crud.wallet import get_wallet_by_user_id
from app.models.user import User

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"description": "Email уже зарегистрирован"},
    },
)
def create_user(data: UserCreate, db: Session = Depends(get_db)) -> UserOut:
    """
    Создаёт пользователя и связанный кошелёк.
    Возвращает данные пользователя.
    """
    # Простейшая проверка на уникальность email (для демо).
    # В реальном проекте — уникальный индекс уже есть, плюс обработка ошибок БД.
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email уже зарегистрирован")

    user = create_user_with_wallet(
        db,
        email=data.email,
        full_name=data.full_name,
        currency=data.currency,
    )
    return user


@router.get("/{user_id}/wallet", response_model=WalletOut)
def get_user_wallet(user_id: int, db: Session = Depends(get_db)) -> WalletOut:
    """
    Возвращает кошелёк пользователя и текущий баланс.
    """
    wallet = get_wallet_by_user_id(db, user_id=user_id)
    if not wallet:
        raise HTTPException(status_code=404, detail="Кошелёк не найден")
    return wallet
