from datetime import datetime, timedelta, timezone
from app.core.firebase import db
from app.core.utils import hash_value, verify_hash
from app.core.models import UserSignup

class UserRepository:
    def __init__(self):
        self._users_collection = None
        self._otps_collection = None

    @property
    def users_collection(self):
        if self._users_collection is None:
            self._users_collection = db.collection('users')
        return self._users_collection

    @property
    def otps_collection(self):
        if self._otps_collection is None:
            self._otps_collection = db.collection('otps')
        return self._otps_collection

    def create_user(self, user_data: UserSignup) -> str:
        user_ref = self.users_collection.document()
        user_ref.set({
            'email': user_data.email,
            'username': user_data.username,
            'appLockPin': hash_value(user_data.app_lock_pin),
            'createdAt': datetime.now(timezone.utc)
        })
        return user_ref.id

    def get_user_by_email(self, email: str):
        users = self.users_collection.where('email', '==', email).limit(1).get()
        if users:
            return users[0]
        return None

    def store_otp(self, email: str, otp: str):
        otp_hash = hash_value(otp)
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)
        self.otps_collection.document(email).set({
            'email': email,
            'otpHash': otp_hash,
            'expiresAt': expires_at,
            'attempts': 0
        })

    def get_otp_data(self, email: str):
        return self.otps_collection.document(email).get()

    def update_otp_attempts(self, email: str, attempts: int):
        self.otps_collection.document(email).update({'attempts': attempts})

    def delete_otp(self, email: str):
        self.otps_collection.document(email).delete()

def get_user_repository():
    return UserRepository()