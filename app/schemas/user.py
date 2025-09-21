from typing import Optional
from pydantic import BaseModel, EmailStr
from pydantic.config import ConfigDict  # v2 стиль


class UserCreate(BaseModel):
    """
    Входная схема для создания пользователя.
    """
    email: EmailStr
    full_name: Optional[str] = None
    currency: str = "RUB"

    # Настройки схемы и пример для OpenAPI
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "demo@example.com",
                "full_name": "Demo User",
                "currency": "RUB",
            }
        }
    )


class UserOut(BaseModel):
    """
    Выходная схема пользователя.
    """
    id: int
    email: EmailStr
    full_name: Optional[str] = None

    # from_attributes позволяет собирать схему из ORM-объекта
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "email": "demo@example.com",
                "full_name": "Demo User",
            }
        },
    )
