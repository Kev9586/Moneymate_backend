from fastapi import APIRouter, Depends, Request
from typing import List
from app.services.account_service import AccountService
from app.core.models import Account, AccountCreate, AccountUpdate

router = APIRouter()

from app.api.dependencies import get_user_id

@router.post("/", response_model=Account)
async def create_account(account_data: AccountCreate, user_id: str = Depends(get_user_id), account_service: AccountService = Depends()):
    return account_service.create_account(user_id, account_data)

@router.get("/", response_model=List[Account])
async def get_all_accounts(user_id: str = Depends(get_user_id), account_service: AccountService = Depends()):
    return account_service.get_all_accounts(user_id)

@router.get("/{account_id}", response_model=Account)
async def get_account(account_id: str, user_id: str = Depends(get_user_id), account_service: AccountService = Depends()):
    return account_service.get_account(user_id, account_id)

@router.patch("/{account_id}", response_model=Account)
async def update_account(account_id: str, update_data: AccountUpdate, user_id: str = Depends(get_user_id), account_service: AccountService = Depends()):
    return account_service.update_account(user_id, account_id, update_data)

@router.delete("/{account_id}")
async def delete_account(account_id: str, user_id: str = Depends(get_user_id), account_service: AccountService = Depends()):
    return account_service.delete_account(user_id, account_id)