from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.auth import RegisterIn, TokenOut
from app.schemas.user import UserOut
from app.crud.user import get_user_by_email, create_user_with_password_and_wallet
from app.core.security import verify_password, create_access_token
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["auth"])

# Схема "Bearer <token>" из заголовка Authorization
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterIn, db: Session = Depends(get_db)) -> UserOut:
    """
    Регистрация пользователя с паролем и созданием кошелька.
    """
    existing = get_user_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email уже зарегистрирован")

    user = create_user_with_password_and_wallet(
        db,
        email=payload.email,
        password=payload.password,
        full_name=payload.full_name,
        currency=payload.currency,
    )
    return user


@router.post("/token", response_model=TokenOut)
def issue_token(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> TokenOut:
    """
    Выдача JWT по логину/паролю (OAuth2 Password Flow).
    Поля формы: username (email), password.
    """
    user = get_user_by_email(db, form.username)
    if not user or not user.password_hash or not verify_password(form.password, user.password_hash):
        # Сообщение нейтральное, чтобы не раскрывать, какое из полей неверно
        raise HTTPException(status_code=400, detail="Неверные учетные данные")

    token = create_access_token(subject=str(user.id))
    return TokenOut(access_token=token)
