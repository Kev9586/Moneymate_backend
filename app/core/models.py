from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

class OTPRequest(BaseModel):
    email: EmailStr

class OTPVerify(BaseModel):
    email: EmailStr
    otp: str = Field(..., min_length=6, max_length=6)

class UserSignup(BaseModel):
    email: EmailStr
    username: str
    app_lock_pin: str = Field(..., min_length=4, max_length=4)

class User(BaseModel):
    uid: str
    email: EmailStr
    username: str
    created_at: datetime

from typing import Optional
from enum import Enum

class TokenResponse(BaseModel):
    token: str

class Account(BaseModel):
    id: Optional[str] = None
    userId: str
    bankName: str
    accountNumberLast4: str
    openingBalance: int
    currentBalance: int
    createdAt: datetime
    archived: Optional[bool] = False

class AccountCreate(BaseModel):
    bankName: str
    accountNumberLast4: str = Field(..., min_length=4, max_length=4)
    openingBalance: int

class AccountUpdate(BaseModel):
    bankName: Optional[str] = None
    accountNumberLast4: Optional[str] = Field(None, min_length=4, max_length=4)

class TransactionType(str, Enum):
    CREDIT = "credit"
    DEBIT = "debit"

class Transaction(BaseModel):
    id: Optional[str] = None
    userId: str
    accountId: str
    type: TransactionType
    amount: int
    note: Optional[str] = None
    transactionDate: datetime

class TransactionCreate(BaseModel):
    accountId: str
    type: TransactionType
    amount: int
    note: Optional[str] = None
    transactionDate: datetime

class TransactionUpdate(BaseModel):
    note: Optional[str] = None