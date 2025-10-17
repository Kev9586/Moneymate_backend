from app.repositories.account_repository import AccountRepository, get_account_repository
from app.repositories.transaction_repository import TransactionRepository, get_transaction_repository
from app.core.models import AccountCreate, AccountUpdate
from app.core.exceptions import AccountNotFoundError, ForbiddenError
from app.core.firebase import db
from fastapi import Depends

class AccountService:
    def __init__(self,
                 account_repo: AccountRepository = Depends(get_account_repository),
                 transaction_repo: TransactionRepository = Depends(get_transaction_repository)):
        self.account_repository = account_repo
        self.transaction_repository = transaction_repo

    def update_balance(self, account_ref, amount):
        transaction = db.transaction()
        @db.transactional
        def update_in_transaction(trans, acc_ref, amt):
            snapshot = acc_ref.get(transaction=trans)
            new_balance = snapshot.get('currentBalance') + amt
            trans.update(acc_ref, {'currentBalance': new_balance})
            return new_balance
        return update_in_transaction(transaction, account_ref, amount)

    def create_account(self, user_id: str, account_data: AccountCreate):
        return self.account_repository.create_account(user_id, account_data).to_dict()

    def get_account(self, user_id: str, account_id: str):
        account = self.account_repository.get_account(account_id)
        if not account.exists:
            raise AccountNotFoundError()

        account_data = account.to_dict()
        if account_data['userId'] != user_id:
            raise ForbiddenError()

        return account_data

    def get_all_accounts(self, user_id: str):
        accounts = self.account_repository.get_all_accounts_for_user(user_id)
        return [acc.to_dict() for acc in accounts]

    def update_account(self, user_id: str, account_id: str, update_data: AccountUpdate):
        self.get_account(user_id, account_id) # for validation
        updated_account = self.account_repository.update_account(account_id, update_data)
        return updated_account.to_dict()

    def delete_account(self, user_id: str, account_id: str):
        self.get_account(user_id, account_id) # for validation
        transactions = self.transaction_repository.get_transactions_for_account(account_id)
        if any(transactions):
            self.account_repository.archive_account(account_id)
            return {"message": "Account archived as it has transactions."}
        else:
            self.account_repository.delete_account(account_id)
            return {"message": "Account deleted successfully."}