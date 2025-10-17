import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock

from app.main import app
from app.services.auth_service import AuthService
from app.services.account_service import AccountService
from app.api.dependencies import get_user_id

# Mock service classes
class MockAuthService:
    def send_otp(self, email: str):
        pass
    def verify_otp_and_get_token(self, email: str, otp: str):
        return "test_token"
    def signup_user(self, user_data):
        return "test_token"

class MockAccountService:
    def get_all_accounts(self, user_id: str):
        return []

@pytest.fixture(scope="module")
def test_client():
    app.dependency_overrides[AuthService] = MockAuthService
    app.dependency_overrides[AccountService] = MockAccountService
    client = TestClient(app)
    yield client
    app.dependency_overrides = {}


def test_send_otp_success(test_client):
    response = test_client.post("/api/v1/auth/send-otp", json={"email": "test@example.com"})
    assert response.status_code == 200
    assert response.json() == {"message": "OTP sent successfully."}

def test_login_success(test_client):
    response = test_client.post("/api/v1/auth/login", json={"email": "test@example.com", "otp": "123456"})
    assert response.status_code == 200
    assert response.json() == {"token": "test_token"}

def test_signup_success(test_client):
    signup_data = {"email": "new@example.com", "username": "newuser", "app_lock_pin": "1234"}
    response = test_client.post("/api/v1/auth/signup", json=signup_data)
    assert response.status_code == 200
    assert response.json() == {"token": "test_token"}

def test_unprotected_route_access(test_client):
    response = test_client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the MoneyMate API"}

def test_protected_route_no_token(test_client):
    response = test_client.get("/api/v1/accounts")
    assert response.status_code == 401

def test_protected_route_invalid_token(test_client):
    response = test_client.get("/api/v1/accounts", headers={"Authorization": "Bearer invalidtoken"})
    assert response.status_code == 401

def test_protected_route_valid_token(test_client):
    response = test_client.get("/api/v1/accounts", headers={"Authorization": "Bearer faketoken"})
    assert response.status_code == 200