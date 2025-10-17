import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime, timedelta, timezone

from app.services.auth_service import AuthService
from app.repositories.user_repository import UserRepository
from app.core.exceptions import ActiveOTPExistsError, InvalidOTPError, MaxOTPRetriesExceededError, OTPExpiredError, UserAlreadyExistsError, UserNotFoundError

@pytest.fixture
def mock_user_repo():
    return MagicMock(spec=UserRepository)

@pytest.fixture
def auth_service(mock_user_repo):
    # Instantiate the service with the mock repository
    return AuthService(user_repo=mock_user_repo)

def test_send_otp_success(auth_service, mock_user_repo):
    mock_user_repo.get_otp_data.return_value.exists = False
    # Mocking the SMTP call remains the same
    with patch('app.services.auth_service.smtplib.SMTP_SSL') as mock_smtp:
        auth_service.send_otp("test@example.com")
        mock_user_repo.store_otp.assert_called_once()
        mock_smtp.assert_called_once()

def test_send_otp_active_otp_exists(auth_service, mock_user_repo):
    mock_user_repo.get_otp_data.return_value.exists = True
    mock_user_repo.get_otp_data.return_value.to_dict.return_value = {
        'expiresAt': datetime.now(timezone.utc) + timedelta(minutes=1)
    }
    with pytest.raises(ActiveOTPExistsError):
        auth_service.send_otp("test@example.com")

def test_verify_otp_success(auth_service, mock_user_repo):
    email = "test@example.com"
    otp = "123456"
    hashed_otp = "hashed_otp"

    mock_user_repo.get_otp_data.return_value.exists = True
    mock_user_repo.get_otp_data.return_value.to_dict.return_value = {
        'otpHash': hashed_otp,
        'expiresAt': datetime.now(timezone.utc) + timedelta(minutes=1),
        'attempts': 0
    }
    mock_user_repo.get_user_by_email.return_value.id = "some_user_id"

    # Mocking firebase_auth is still needed as it's a direct dependency
    with patch('app.services.auth_service.verify_hash', return_value=True), \
         patch('app.services.auth_service.firebase_auth') as mock_auth:
        mock_auth.create_custom_token.return_value = b'test_token'
        token = auth_service.verify_otp_and_get_token(email, otp)
        assert token == 'test_token'
        mock_user_repo.delete_otp.assert_called_once_with(email)

def test_verify_otp_invalid(auth_service, mock_user_repo):
    email = "test@example.com"
    otp = "123456"

    mock_user_repo.get_otp_data.return_value.exists = True
    mock_user_repo.get_otp_data.return_value.to_dict.return_value = {
        'otpHash': 'hashed_otp',
        'expiresAt': datetime.now(timezone.utc) + timedelta(minutes=1),
        'attempts': 0
    }

    with patch('app.services.auth_service.verify_hash', return_value=False):
        with pytest.raises(InvalidOTPError):
            auth_service.verify_otp_and_get_token(email, otp)
        mock_user_repo.update_otp_attempts.assert_called_once_with(email, 1)

def test_verify_otp_expired(auth_service, mock_user_repo):
    email = "test@example.com"
    otp = "123456"

    mock_user_repo.get_otp_data.return_value.exists = True
    mock_user_repo.get_otp_data.return_value.to_dict.return_value = {
        'otpHash': 'hashed_otp',
        'expiresAt': datetime.now(timezone.utc) - timedelta(minutes=1),
        'attempts': 0
    }

    with pytest.raises(OTPExpiredError):
        auth_service.verify_otp_and_get_token(email, otp)
    mock_user_repo.delete_otp.assert_called_once_with(email)

def test_verify_otp_max_retries(auth_service, mock_user_repo):
    email = "test@example.com"
    otp = "123456"

    mock_user_repo.get_otp_data.return_value.exists = True
    mock_user_repo.get_otp_data.return_value.to_dict.return_value = {
        'otpHash': 'hashed_otp',
        'expiresAt': datetime.now(timezone.utc) + timedelta(minutes=1),
        'attempts': 5
    }

    with pytest.raises(MaxOTPRetriesExceededError):
        auth_service.verify_otp_and_get_token(email, otp)
    mock_user_repo.delete_otp.assert_called_once_with(email)

def test_signup_user_success(auth_service, mock_user_repo):
    mock_user_repo.get_user_by_email.return_value = None
    mock_user_repo.create_user.return_value = "new_user_id"

    user_data = MagicMock()
    user_data.email = "new@example.com"

    with patch('app.services.auth_service.firebase_auth') as mock_auth:
        mock_auth.create_custom_token.return_value = b'test_token'
        token = auth_service.signup_user(user_data)
        assert token == 'test_token'
        mock_user_repo.create_user.assert_called_once()

def test_signup_user_already_exists(auth_service, mock_user_repo):
    mock_user_repo.get_user_by_email.return_value = True
    user_data = MagicMock()
    user_data.email = "existing@example.com"
    with pytest.raises(UserAlreadyExistsError):
        auth_service.signup_user(user_data)