from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

class OTPRequest(BaseModel):
    email: EmailStr

class OTPVerify(BaseModel):
    email: EmailStr
    otp: str = Field(..., min_length=6, max_length=6)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

from pydantic import validator, model_validator
import re

class UserSignup(BaseModel):
    email: EmailStr
    username: str
    phone_number: str = Field(..., min_length=10, max_length=15)
    password: str
    confirm_password: str

    @model_validator(mode = 'after')
    def passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError('Passwords do not match')
        return self

    @validator('password')
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'[0-9]', v):
            raise ValueError('Password must contain at least one digit')
        if not re.search(r'[^A-Za-z0-9]', v):
            raise ValueError('Password must contain at least one special character')
        return v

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