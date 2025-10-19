from datetime import datetime, timezone
from app.core.firebase import get_db
from app.core.models import AccountCreate, AccountUpdate
from fastapi import Depends

class AccountRepository:
    def __init__(self, db = Depends(get_db)):
        self.db = db
        self._collection = None

    @property
    def collection(self):
        if self._collection is None:
            self._collection = self.db.collection('accounts')
        return self._collection

    def create_account(self, user_id: str, account_data: AccountCreate):
        account_ref = self.collection.document()
        account_ref.set({
            'userId': user_id,
            'bankName': account_data.bankName,
            'accountNumberLast4': account_data.accountNumberLast4,
            'openingBalance': account_data.openingBalance,
            'currentBalance': account_data.openingBalance,
            'createdAt': datetime.now(timezone.utc),
            'archived': False
        })
        return account_ref.get()

    def get_account(self, account_id: str):
        return self.collection.document(account_id).get()

    def get_all_accounts_for_user(self, user_id: str):
        return self.collection.where('userId', '==', user_id).stream()

    def update_account(self, account_id: str, update_data: AccountUpdate):
        self.collection.document(account_id).update(update_data.dict(exclude_unset=True))
        return self.get_account(account_id)

    def archive_account(self, account_id: str):
        self.collection.document(account_id).update({'archived': True})

    def delete_account(self, account_id: str):
        self.collection.document(account_id).delete()

def get_account_repository(db = Depends(get_db)):
    return AccountRepository(db)