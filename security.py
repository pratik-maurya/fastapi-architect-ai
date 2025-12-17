from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt # This library creates the tokens

# This tells the system to use "Bcrypt", the industry standard for hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """Takes a plain password (e.g., 'secret') and turns it into gibberish."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Checks if the password matches the hash."""
    return pwd_context.verify(plain_password, hashed_password)

SECRET_KEY = "my_super_secret_architect_key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict):
    """Creates a digital badge (JWT) that expires in 30 minutes."""
    to_encode = data.copy()
    
    # Set expiration time
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    
    # Sign the token using our Secret Key
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str):
    """
    Takes a token, verifies the signature, and returns the username.
    If the token is fake or expired, it returns None.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("sub") # "sub" holds the username
    except:
        return None