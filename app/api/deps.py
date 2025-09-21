from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from jose import JWTError

from app.db.session import get_db
from app.api.routes.auth import oauth2_scheme
from app.core.security import decode_token
from app.crud.user import get_user_by_id
from app.models.user import User


def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)) -> User:
    """
    Извлекает текущего пользователя из JWT токена.
    Требует заголовок Authorization: Bearer <token>.
    """
    unauthorized = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неавторизован")
    try:
        payload = decode_token(token)
        sub = payload.get("sub")
        if not sub:
            raise unauthorized
        user_id = int(sub)
    except (JWTError, ValueError):
        raise unauthorized

    user = get_user_by_id(db, user_id)
    if not user:
        raise unauthorized
    return user
