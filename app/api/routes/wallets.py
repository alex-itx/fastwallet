from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from decimal import Decimal

from app.db.session import get_db
from app.schemas.transaction import OperationIn, TransactionOut
from app.schemas.wallet import WalletOut, OperationResult
from app.crud.wallet import get_wallet_by_user_id, deposit, withdraw
from app.crud.transaction import list_transactions_by_user
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/wallets", tags=["wallets"])


def _check_owner_or_404(current_user: User, user_id: int):
    """
    Гарантирует, что доступ возможен только к собственному кошельку.
    """
    if current_user.id != user_id:
        # Нумерация и сообщения без утечек информации
        raise HTTPException(status_code=404, detail="Кошелёк не найден")


@router.get("/{user_id}", response_model=WalletOut, responses={404: {"description": "Кошелёк не найден"}})
def get_wallet(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> WalletOut:
    _check_owner_or_404(current_user, user_id)
    wallet = get_wallet_by_user_id(db, user_id=user_id)
    if not wallet:
        raise HTTPException(status_code=404, detail="Кошелёк не найден")
    return wallet


@router.post(
    "/{user_id}/deposit",
    response_model=OperationResult,
    status_code=status.HTTP_200_OK,
    responses={404: {"description": "Кошелёк не найден"}, 400: {"description": "Некорректная сумма"}},
)
def wallet_deposit(
    user_id: int,
    payload: OperationIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> OperationResult:
    _check_owner_or_404(current_user, user_id)
    try:
        wallet, tx = deposit(db, user_id=user_id, amount=Decimal(payload.amount), description=payload.description)
    except ValueError as e:
        code = str(e)
        if code == "wallet_not_found":
            raise HTTPException(status_code=404, detail="Кошелёк не найден")
        if code == "amount_must_be_positive":
            raise HTTPException(status_code=400, detail="Сумма должна быть положительной")
        raise
    return OperationResult(wallet=wallet, transaction=tx)


@router.post(
    "/{user_id}/withdraw",
    response_model=OperationResult,
    status_code=status.HTTP_200_OK,
    responses={
        404: {"description": "Кошелёк не найден"},
        400: {"description": "Сумма должна быть положительной или недостаточно средств"},
    },
)
def wallet_withdraw(
    user_id: int,
    payload: OperationIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> OperationResult:
    _check_owner_or_404(current_user, user_id)
    try:
        wallet, tx = withdraw(db, user_id=user_id, amount=Decimal(payload.amount), description=payload.description)
    except ValueError as e:
        code = str(e)
        if code == "wallet_not_found":
            raise HTTPException(status_code=404, detail="Кошелёк не найден")
        if code == "amount_must_be_positive":
            raise HTTPException(status_code=400, detail="Сумма должна быть положительной")
        if code == "insufficient_funds":
            raise HTTPException(status_code=400, detail="Недостаточно средств")
        raise
    return OperationResult(wallet=wallet, transaction=tx)


@router.get(
    "/{user_id}/transactions",
    response_model=list[TransactionOut],
    responses={404: {"description": "Кошелёк не найден"}},
)
def wallet_transactions(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    limit: int = Query(50, ge=1, le=200, description="Максимум записей в ответе"),
    offset: int = Query(0, ge=0, description="Смещение для пагинации"),
) -> list[TransactionOut]:
    _check_owner_or_404(current_user, user_id)
    wallet = get_wallet_by_user_id(db, user_id=user_id)
    if not wallet:
        raise HTTPException(status_code=404, detail="Кошелёк не найден")
    items = list_transactions_by_user(db, user_id=user_id, limit=limit, offset=offset)
    return list(items)
