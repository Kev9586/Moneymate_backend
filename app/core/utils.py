import random
import bcrypt

def generate_otp(length: int = 6) -> str:
    """Generate a random OTP of a given length."""
    return "".join([str(random.randint(0, 9)) for _ in range(length)])

def hash_value(value: str) -> str:
    """Hash a value using bcrypt."""
    salt = bcrypt.gensalt()
    hashed_value = bcrypt.hashpw(value.encode('utf-8'), salt)
    return hashed_value.decode('utf-8')

def verify_hash(value: str, hashed_value: str) -> bool:
    """Verify a value against a bcrypt hash."""
    return bcrypt.checkpw(value.encode('utf-8'), hashed_value.encode('utf-8'))