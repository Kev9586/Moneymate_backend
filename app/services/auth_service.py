import smtplib
from email.message import EmailMessage
from datetime import datetime, timezone

from app.core.config import settings
from app.core.utils import generate_otp, verify_hash
from app.repositories.user_repository import UserRepository, get_user_repository
from app.core.exceptions import (
    ActiveOTPExistsError,
    InvalidOTPError,
    MaxOTPRetriesExceededError,
    OTPExpiredError,
    UserAlreadyExistsError,
    InvalidCredentialsError,
    MoneyMateException,
    RateLimitError
)
from app.core.firebase import get_auth
from fastapi import Depends
from app.core.models import UserSignup, UserLogin, OTPVerify
import firebase_admin.auth

class AuthService:
    def __init__(self, user_repo: UserRepository = Depends(get_user_repository)):
        self.user_repository = user_repo
        self.firebase_auth = get_auth()

    def login(self, login_data: UserLogin) -> str:
        try:
            # Sign in with email and password
            user = self.firebase_auth.get_user_by_email(login_data.email)
            # Note: The Admin SDK does not directly verify passwords. 
            # Password verification should be handled on the client-side with the Firebase SDK.
            # This method creates a custom token for an existing user.
            custom_token = self.firebase_auth.create_custom_token(user.uid)
            return custom_token.decode('utf-8')
        except firebase_admin.auth.UserNotFoundError:
            raise InvalidCredentialsError("Invalid email or password")
        except Exception as e:
            raise InvalidCredentialsError(f"Invalid email or password: {e}")

    def signup_request(self, user_data: UserSignup):
        if self.user_repository.get_user_by_email(user_data.email) or \
           self.user_repository.get_user_by_phone_number(user_data.phone_number):
            raise UserAlreadyExistsError("Email or phone already registered")

        self.user_repository.create_pending_user(user_data)
        self.send_otp(user_data.email)

    def verify_signup_and_create_user(self, otp_verify_data: OTPVerify) -> str:
        self._validate_otp(otp_verify_data.email, otp_verify_data.otp)

        pending_user_ref = self.user_repository.get_pending_user(otp_verify_data.email)
        if not pending_user_ref.exists:
            raise MoneyMateException("SIGNUP_PROCESS_ERROR", "Signup process was not initiated correctly.")

        user_data = pending_user_ref.to_dict()
        
        if self.user_repository.get_user_by_email(user_data['email']) or \
           self.user_repository.get_user_by_phone_number(user_data['phone_number']):
            raise UserAlreadyExistsError("Email or phone already registered")

        try:
            # Create user in Firebase Authentication
            firebase_user = self.firebase_auth.create_user(
                email=user_data['email'],
                password=user_data['password']
            )
            user_id = firebase_user.uid
            
            # Remove password from user_data before storing in Firestore
            if 'password' in user_data:
                del user_data['password']
            if 'passwordHash' in user_data:
                del user_data['passwordHash']

            # Now, create the user in Firestore with the same UID
            self.user_repository.create_user(user_data, user_id)

            custom_token = self.firebase_auth.create_custom_token(user_id)
        
            self.user_repository.delete_pending_user(otp_verify_data.email)
            self.user_repository.delete_otp(otp_verify_data.email)

            return custom_token.decode('utf-8')
        except Exception as e:
            # A more robust implementation would be to delete the user from Firebase Auth if creation in Firestore fails.
            raise MoneyMateException("SIGNUP_FAILED", f"Failed to create user: {e}")

    def send_otp(self, email: str):
        recent_otps = self.user_repository.get_recent_otps(email)
        if len(recent_otps) >= 3:
            raise RateLimitError("Too many OTP requests. Please try again later.")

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

        print(f"Attempting to send OTP via SMTP. Host: {settings.SMTP_HOST}, Port: {settings.SMTP_PORT}, User: {settings.SMTP_USER}")
        try:
            # Port 587 uses STARTTLS
            if settings.SMTP_PORT == 587:
                with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                    server.starttls()
                    server.login(settings.SMTP_USER, settings.SMTP_PASS)
                    server.send_message(msg)
            # Port 465 uses SMTP_SSL
            else:
                with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                    server.login(settings.SMTP_USER, settings.SMTP_PASS)
                    server.send_message(msg)
            print("OTP email sent successfully.")
        except Exception as e:
            print(f"Failed to send email. Error: {e}")
            print("Please check your SMTP settings in the .env file and ensure they are correct.")

    def _validate_otp(self, email: str, otp: str):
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

        # Allow a fixed OTP for testing environments
        if settings.APP_ENV == "test" and otp == "123456":
            return

        if not verify_hash(otp, otp_data['otpHash']):
            self.user_repository.update_otp_attempts(email, otp_data['attempts'] + 1)
            raise InvalidOTPError("Invalid OTP.")