from fastapi import APIRouter, HTTPException, status, Depends
from app.core.models import OTPRequest, OTPVerify, UserSignup, TokenResponse
from app.services.auth_service import AuthService
from app.core.exceptions import MoneyMateException

router = APIRouter()

@router.post("/send-otp", status_code=status.HTTP_200_OK)
def send_otp(request: OTPRequest, auth_service: AuthService = Depends()):
    try:
        auth_service.send_otp(request.email)
        return {"message": "OTP sent successfully."}
    except MoneyMateException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail={"code": e.code, "message": e.message})

@router.post("/login", response_model=TokenResponse)
def login(request: OTPVerify, auth_service: AuthService = Depends()):
    try:
        token = auth_service.verify_otp_and_get_token(request.email, request.otp)
        return TokenResponse(token=token)
    except MoneyMateException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail={"code": e.code, "message": e.message})

@router.post("/signup", response_model=TokenResponse)
def signup(request: UserSignup, auth_service: AuthService = Depends()):
    try:
        token = auth_service.signup_user(request)
        return TokenResponse(token=token)
    except MoneyMateException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail={"code": e.code, "message": e.message})