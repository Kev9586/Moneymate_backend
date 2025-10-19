class MoneyMateException(Exception):
    def __init__(self, code: str, message: str, details: dict = None):
        self.code = code
        self.message = message
        self.details = details or {}
        super().__init__(self.message)

class ActiveOTPExistsError(MoneyMateException):
    def __init__(self, message="An active OTP already exists for this email."):
        super().__init__("ACTIVE_OTP_EXISTS", message)

class InvalidOTPError(MoneyMateException):
    def __init__(self, message="Invalid OTP."):
        super().__init__("INVALID_OTP", message)

class MaxOTPRetriesExceededError(MoneyMateException):
    def __init__(self, message="Maximum OTP retries exceeded."):
        super().__init__("MAX_OTP_RETRIES_EXCEEDED", message)

class OTPExpiredError(MoneyMateException):
    def __init__(self, message="OTP has expired."):
        super().__init__("OTP_EXPIRED", message)

class UserAlreadyExistsError(MoneyMateException):
    def __init__(self, message="User with this email already exists."):
        super().__init__("USER_ALREADY_EXISTS", message)

class UserNotFoundError(MoneyMateException):
    def __init__(self, message="User not found."):
        super().__init__("USER_NOT_FOUND", message)

class AuthError(MoneyMateException):
    def __init__(self, message="Invalid or expired token"):
        super().__init__("AUTH_ERROR", message)

class AccountNotFoundError(MoneyMateException):
    def __init__(self, message="Account not found."):
        super().__init__("ACCOUNT_NOT_FOUND", message)

class ForbiddenError(MoneyMateException):
    def __init__(self, message="You do not have permission to access this resource."):
        super().__init__("FORBIDDEN", message)

class TransactionNotFoundError(MoneyMateException):
    def __init__(self, message="Transaction not found."):
        super().__init__("TRANSACTION_NOT_FOUND", message)

class InvalidCredentialsError(MoneyMateException):
    def __init__(self, message="Invalid email or password."):
        super().__init__("INVALID_CREDENTIALS", message)

class IdempotencyKeyError(MoneyMateException):
    def __init__(self, message="Idempotency key has already been used."):
        super().__init__("IDEMPOTENCY_KEY_ALREADY_USED", message)

class RateLimitError(MoneyMateException):
    def __init__(self, message="Too many OTP requests. Please try again later."):
        super().__init__("RATE_LIMIT_EXCEEDED", message)