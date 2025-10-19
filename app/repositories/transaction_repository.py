from datetime import datetime, timezone
from app.core.firebase import get_db
from app.core.models import TransactionCreate, TransactionUpdate
from fastapi import Depends

class TransactionRepository:
    def __init__(self, db = Depends(get_db)):
        self.db = db
        self._collection = None
        self._idempotency_collection = None

    @property
    def collection(self):
        if self._collection is None:
            self._collection = self.db.collection('transactions')
        return self._collection

    @property
    def idempotency_collection(self):
        if self._idempotency_collection is None:
            self._idempotency_collection = self.db.collection('idempotency_keys')
        return self._idempotency_collection

    def check_idempotency_key(self, key: str):
        return self.idempotency_collection.document(key).get().exists

    def store_idempotency_key(self, key: str):
        self.idempotency_collection.document(key).set({'createdAt': datetime.now(timezone.utc)})

    def create_transaction(self, user_id: str, transaction_data: TransactionCreate):
        transaction_ref = self.collection.document()
        data = transaction_data.dict()
        data['userId'] = user_id
        transaction_ref.set(data)
        return transaction_ref.get()

    def get_transaction(self, transaction_id: str):
        return self.collection.document(transaction_id).get()

    def get_transactions_for_account(self, account_id: str, date_from=None, date_to=None, type=None):
        query = self.collection.where('accountId', '==', account_id)
        if date_from:
            query = query.where('transactionDate', '>=', date_from)
        if date_to:
            query = query.where('transactionDate', '<=', date_to)
        if type:
            query = query.where('type', '==', type)
        return query.stream()

    def update_transaction(self, transaction_id: str, update_data: TransactionUpdate):
        self.collection.document(transaction_id).update(update_data.dict(exclude_unset=True))
        return self.get_transaction(transaction_id)

    def delete_transaction(self, transaction_id: str):
        self.collection.document(transaction_id).delete()

def get_transaction_repository(db = Depends(get_db)):
    return TransactionRepository(db)