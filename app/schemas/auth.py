from pydantic import BaseModel, EmailStr, Field
from pydantic.config import ConfigDict


class RegisterIn(BaseModel):
    """
    Входные данные для регистрации пользователя.
    """
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    full_name: str | None = None
    currency: str = "RUB"

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "user@example.com",
                "password": "secret123",
                "full_name": "User",
                "currency": "RUB",
            }
        }
    )


class TokenOut(BaseModel):
    """
    Токен доступа.
    """
    access_token: str
    token_type: str = "bearer"
