from fastapi import APIRouter, HTTPException, status, Depends
from app.core.models import OTPVerify, UserSignup, TokenResponse, UserLogin
from app.services.auth_service import AuthService
from app.core.exceptions import MoneyMateException

router = APIRouter()

@router.post("/signup", status_code=status.HTTP_200_OK)
def signup_request(request: UserSignup, auth_service: AuthService = Depends()):
    try:
        auth_service.signup_request(request)
        return {"message": "OTP sent for verification."}
    except MoneyMateException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail={"code": e.code, "message": e.message})

@router.post("/signup/verify", response_model=TokenResponse)
def signup_verify(request: OTPVerify, auth_service: AuthService = Depends()):
    try:
        token = auth_service.verify_signup_and_create_user(request)
        return TokenResponse(token=token)
    except MoneyMateException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail={"code": e.code, "message": e.message})

@router.post("/login", response_model=TokenResponse)
def login(request: UserLogin, auth_service: AuthService = Depends()):
    try:
        token = auth_service.login(request)
        return TokenResponse(token=token)
    except MoneyMateException as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail={"code": e.code, "message": e.message})
