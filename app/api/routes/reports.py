from fastapi import APIRouter, Depends, Request, Query
from typing import List, Optional
from datetime import datetime
from app.services.report_service import ReportService
from app.core.models import Transaction, TransactionType

router = APIRouter()

from app.api.dependencies import get_user_id

@router.get("/accounts/{account_id}/transactions", response_model=List[Transaction])
async def get_transactions_for_account(
    account_id: str,
    user_id: str = Depends(get_user_id),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    type: Optional[TransactionType] = Query(None),
    report_service: ReportService = Depends()
):
    return report_service.get_transactions_for_account(user_id, account_id, date_from, date_to, type)