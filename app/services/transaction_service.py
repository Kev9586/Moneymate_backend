from app.repositories.transaction_repository import TransactionRepository, get_transaction_repository
from app.repositories.account_repository import AccountRepository, get_account_repository
from app.services.account_service import AccountService
from app.core.models import TransactionCreate, TransactionUpdate, TransactionType
from app.core.exceptions import AccountNotFoundError, ForbiddenError, TransactionNotFoundError, IdempotencyKeyError
from fastapi import Depends

class TransactionService:
    def __init__(self,                 transaction_repo: TransactionRepository = Depends(get_transaction_repository),
                 account_repo: AccountRepository = Depends(get_account_repository),
                 account_service: AccountService = Depends()):
        self.transaction_repository = transaction_repo
        self.account_repository = account_repo
        self.account_service = account_service

    def create_transaction(self, user_id: str, transaction_data: TransactionCreate, idempotency_key: str = None):
        if idempotency_key and self.transaction_repository.check_idempotency_key(idempotency_key):
            raise IdempotencyKeyError()

        account_ref = self.account_repository.collection.document(transaction_data.accountId)
        account = account_ref.get()
        if not account.exists:
            raise AccountNotFoundError()

        account_data = account.to_dict()
        if account_data['userId'] != user_id:
            raise ForbiddenError()

        amount_to_update = transaction_data.amount if transaction_data.type == TransactionType.CREDIT else -transaction_data.amount

        transaction = self.account_repository.db.transaction()
        self.account_service.update_balance(account_ref, amount_to_update, transaction)

        new_transaction = self.transaction_repository.create_transaction(user_id, transaction_data)

        if idempotency_key:
            self.transaction_repository.store_idempotency_key(idempotency_key)

        return new_transaction.to_dict()

    def get_transaction(self, user_id: str, transaction_id: str):
        transaction = self.transaction_repository.get_transaction(transaction_id)
        if not transaction.exists:
            raise TransactionNotFoundError()

        transaction_data = transaction.to_dict()
        if transaction_data['userId'] != user_id:
            raise ForbiddenError()

        return transaction_data

    def update_transaction(self, user_id: str, transaction_id: str, update_data: TransactionUpdate):
        transaction = self.get_transaction(user_id, transaction_id) # validation

        # Logic to revert old transaction amount and apply new one if amount is updatable
        # For now, only note is updatable, so no balance change.

        updated_transaction = self.transaction_repository.update_transaction(transaction_id, update_data)
        return updated_transaction.to_dict()

    def delete_transaction(self, user_id: str, transaction_id: str):
        transaction = self.get_transaction(user_id, transaction_id) # validation

        account_ref = self.account_repository.collection.document(transaction['accountId'])
        amount_to_revert = -transaction['amount'] if transaction['type'] == TransactionType.CREDIT else transaction['amount']

        transaction_obj = self.account_repository.db.transaction()
        self.account_service.update_balance(account_ref, amount_to_revert, transaction_obj)

        self.transaction_repository.delete_transaction(transaction_id)
        return {"message": "Transaction deleted successfully."}