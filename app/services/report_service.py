from app.repositories.transaction_repository import TransactionRepository, get_transaction_repository
from app.services.account_service import AccountService
from app.core.exceptions import AccountNotFoundError, ForbiddenError
from fastapi import Depends

class ReportService:
    def __init__(self,
                 transaction_repo: TransactionRepository = Depends(get_transaction_repository),
                 account_service: AccountService = Depends()):
        self.transaction_repository = transaction_repo
        self.account_service = account_service

    def get_transactions_for_account(self, user_id: str, account_id: str, date_from=None, date_to=None, type=None):
        # This will validate that the user has access to the account
        self.account_service.get_account(user_id, account_id)

        transactions = self.transaction_repository.get_transactions_for_account(
            account_id, date_from, date_to, type
        )
        return [tx.to_dict() for tx in transactions]