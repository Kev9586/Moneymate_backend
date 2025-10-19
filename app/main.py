from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import firebase_admin
from app.core.firebase import initialize_firebase
from app.api.routes import auth as auth_router
from app.api.middleware.auth_middleware import auth_middleware
from app.core.exceptions import MoneyMateException
from app.api.routes import accounts as accounts_router
from app.api.routes import transactions as transactions_router
from app.api.routes import reports as reports_router
from app.core.config import settings
from contextlib import asynccontextmanager
from starlette.middleware import Middleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_firebase()
    yield

app = FastAPI(
    title="MoneyMate API",
    description="Backend for the MoneyMate MVP",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

@app.exception_handler(MoneyMateException)
async def moneymate_exception_handler(request: Request, exc: MoneyMateException):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"code": exc.code, "message": exc.message, "details": exc.details},
    )

app.include_router(auth_router.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(accounts_router.router, prefix="/api/v1/accounts", tags=["Account Management"])
app.include_router(transactions_router.router, prefix="/api/v1/transactions", tags=["Transaction Management"])
app.include_router(reports_router.router, prefix="/api/v1", tags=["Reporting"])


@app.get("/")
def read_root():
    return {"message": "Welcome to the MoneyMate API"}