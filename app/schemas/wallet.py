from decimal import Decimal
from pydantic import BaseModel
from pydantic.config import ConfigDict

# Импортируем схему транзакции для результата операций
from app.schemas.transaction import TransactionOut


class WalletOut(BaseModel):
    """
    Выходная схема кошелька.
    """
    id: int
    user_id: int
    balance: Decimal
    currency: str

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "user_id": 1,
                "balance": "100.00",
                "currency": "RUB",
            }
        },
    )


class OperationResult(BaseModel):
    """
    Результат операции с кошельком: обновлённый кошелёк и созданная транзакция.
    """
    wallet: WalletOut
    transaction: TransactionOut
