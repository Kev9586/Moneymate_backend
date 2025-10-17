from fastapi import APIRouter, Depends, Request, Header
from typing import Optional
from app.services.transaction_service import TransactionService
from app.core.models import Transaction, TransactionCreate, TransactionUpdate

router = APIRouter()

from app.api.dependencies import get_user_id

@router.post("/", response_model=Transaction)
async def create_transaction(
    transaction_data: TransactionCreate,
    user_id: str = Depends(get_user_id),
    idempotency_key: Optional[str] = Header(None),
    transaction_service: TransactionService = Depends()
):
    return transaction_service.create_transaction(user_id, transaction_data, idempotency_key)

@router.patch("/{transaction_id}", response_model=Transaction)
async def update_transaction(
    transaction_id: str,
    update_data: TransactionUpdate,
    user_id: str = Depends(get_user_id),
    transaction_service: TransactionService = Depends()
):
    return transaction_service.update_transaction(user_id, transaction_id, update_data)

@router.delete("/{transaction_id}")
async def delete_transaction(transaction_id: str, user_id: str = Depends(get_user_id), transaction_service: TransactionService = Depends()):
    return transaction_service.delete_transaction(user_id, transaction_id)