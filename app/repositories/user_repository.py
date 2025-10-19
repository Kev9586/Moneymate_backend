from datetime import datetime, timedelta, timezone
from app.core.firebase import get_db
from app.core.utils import hash_value, verify_hash
from app.core.models import UserSignup
from fastapi import Depends

class UserRepository:
    def __init__(self, db = Depends(get_db)):
        self.db = db
        self._users_collection = None
        self._otps_collection = None
        self._pending_users_collection = None

    @property
    def users_collection(self):
        if self._users_collection is None:
            self._users_collection = self.db.collection('users')
        return self._users_collection

    @property
    def otps_collection(self):
        if self._otps_collection is None:
            self._otps_collection = self.db.collection('otps')
        return self._otps_collection

    @property
    def pending_users_collection(self):
        if self._pending_users_collection is None:
            self._pending_users_collection = self.db.collection('pending_users')
        return self._pending_users_collection

    def create_pending_user(self, user_data: UserSignup):
        self.pending_users_collection.document(user_data.email).set({
            'email': user_data.email,
            'username': user_data.username,
            'phone_number': user_data.phone_number,
            'password': user_data.password,
            'createdAt': datetime.now(timezone.utc)
        })

    def get_pending_user(self, email: str):
        return self.pending_users_collection.document(email).get()

    def delete_pending_user(self, email: str):
        self.pending_users_collection.document(email).delete()

    def create_user(self, user_data: dict, user_id: str = None) -> str:
        if user_id:
            user_ref = self.users_collection.document(user_id)
            if 'uid' in user_data:
                del user_data['uid']
        else:
            user_ref = self.users_collection.document()
        user_ref.set(user_data)
        return user_ref.id

    def get_user_by_email(self, email: str):
        users = self.users_collection.where('email', '==', email).limit(1).get()
        if users:
            return users[0]
        return None

    def get_user_by_phone_number(self, phone_number: str):
        users = self.users_collection.where('phone_number', '==', phone_number).limit(1).get()
        if users:
            return users[0]
        return None

    def store_otp(self, email: str, otp: str):
        otp_hash = hash_value(otp)
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(minutes=5)
        self.otps_collection.document(email).set({
            'email': email,
            'otpHash': otp_hash,
            'expiresAt': expires_at,
            'createdAt': now,
            'attempts': 0
        })

    def get_otp_data(self, email: str):
        return self.otps_collection.document(email).get()

    def get_recent_otps(self, email: str):
        one_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
        return self.otps_collection.where('email', '==', email).where('createdAt', '>=', one_hour_ago).get()

    def update_otp_attempts(self, email: str, attempts: int):
        self.otps_collection.document(email).update({'attempts': attempts})

    def delete_otp(self, email: str):
        self.otps_collection.document(email).delete()

def get_user_repository(db = Depends(get_db)):
    return UserRepository(db)