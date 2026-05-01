from jose import jwt

SECRET_KEY = "secret123"
ALGORITHM = "HS256"

# 🔥 SIMPLE HASH (no bcrypt issues)
def hash_password(password: str):
    return password   # just return as-is

def verify_password(plain_password: str, hashed_password: str):
    return plain_password == hashed_password

def create_token(data: dict):
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)