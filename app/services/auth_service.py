import smtplib
from email.message import EmailMessage
from datetime import datetime, timezone

from app.core.config import settings
from app.core.utils import generate_otp
from app.repositories.user_repository import UserRepository, get_user_repository
from app.core.exceptions import (
    ActiveOTPExistsError,
    InvalidOTPError,
    MaxOTPRetriesExceededError,
    OTPExpiredError,
    UserAlreadyExistsError,
    UserNotFoundError
)
from app.core.utils import verify_hash
from app.core.firebase import firebase_auth
from fastapi import Depends

class AuthService:
    def __init__(self, user_repo: UserRepository = Depends(get_user_repository)):
        self.user_repository = user_repo

    def send_otp(self, email: str):
        existing_otp = self.user_repository.get_otp_data(email)
        if existing_otp.exists:
            otp_data = existing_otp.to_dict()
            if otp_data['expiresAt'] > datetime.now(timezone.utc):
                raise ActiveOTPExistsError("An active OTP already exists for this email.")

        otp = generate_otp()
        self.user_repository.store_otp(email, otp)

        msg = EmailMessage()
        msg.set_content(f"Your MoneyMate OTP is {otp}")
        msg['Subject'] = "Your OTP Code"
        msg['From'] = settings.SMTP_USER
        msg['To'] = email

        try:
            with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.login(settings.SMTP_USER, settings.SMTP_PASS)
                server.send_message(msg)
        except Exception as e:
            # In a real app, you'd want to handle this more gracefully
            # For now, we'll just print the error
            print(f"Failed to send email: {e}")
            # In a production scenario, you might want to raise a custom exception here
            # raise EmailSendingError("Failed to send OTP email.")

    def verify_otp_and_get_token(self, email: str, otp: str) -> str:
        otp_ref = self.user_repository.get_otp_data(email)
        if not otp_ref.exists:
            raise InvalidOTPError("Invalid or expired OTP.")

        otp_data = otp_ref.to_dict()

        if otp_data['expiresAt'] < datetime.now(timezone.utc):
            self.user_repository.delete_otp(email)
            raise OTPExpiredError("OTP has expired.")

        if otp_data['attempts'] >= 5:
            self.user_repository.delete_otp(email)
            raise MaxOTPRetriesExceededError("Maximum OTP retries exceeded.")

        if not verify_hash(otp, otp_data['otpHash']):
            self.user_repository.update_otp_attempts(email, otp_data['attempts'] + 1)
            raise InvalidOTPError("Invalid OTP.")

        user = self.user_repository.get_user_by_email(email)
        if not user:
            # This case can be for sign-up after OTP verification
            # Or you can handle it as an error if user must exist
            raise UserNotFoundError("User not found.")

        self.user_repository.delete_otp(email)

        custom_token = firebase_auth.create_custom_token(user.id)
        return custom_token.decode('utf-8')

    def signup_user(self, user_data):
        if self.user_repository.get_user_by_email(user_data.email):
            raise UserAlreadyExistsError("User with this email already exists.")

        # In a real scenario, you might want to send an OTP first
        # and then create the user upon successful verification.
        # For this implementation, we are creating the user directly.

        user_id = self.user_repository.create_user(user_data)
        custom_token = firebase_auth.create_custom_token(user_id)
        return custom_token.decode('utf-8')