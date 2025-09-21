from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, condecimal
from pydantic.config import ConfigDict


class OperationIn(BaseModel):
    """
    Вход для операций пополнения/списания.
    """
    amount: condecimal(gt=0, max_digits=20, decimal_places=2)
    description: Optional[str] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"amount": "150.25", "description": "Пополнение тест"}
        }
    )


class TransactionOut(BaseModel):
    """
    Выходная схема транзакции.
    """
    id: int
    wallet_id: int
    type: str
    amount: Decimal
    description: Optional[str] = None

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 10,
                "wallet_id": 1,
                "type": "deposit",
                "amount": "150.25",
                "description": "Пополнение тест",
            }
        },
    )
