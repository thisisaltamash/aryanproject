from fastapi import Request, Form, Depends
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from sqlalchemy.orm import Session
from database import get_db
from passlib.context import CryptContext
import models
import os

templates = Jinja2Templates(directory="templates")

SECRET_KEY = os.getenv("SECRET_KEY", "medicore-hms-secret-key-2024-dev-only")
COOKIE_NAME = "hms_session"
serializer = URLSafeTimedSerializer(SECRET_KEY)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ---------- Password helpers ----------
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

# ---------- Session helpers ----------
def create_session_token(user_id: int, username: str, role: str) -> str:
    return serializer.dumps({"id": user_id, "username": username, "role": role})

def get_current_user(request: Request):
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None
    try:
        data = serializer.loads(token, max_age=86400)  # 24 hour expiry
        return data
    except (BadSignature, SignatureExpired):
        return None

def require_login(request: Request):
    user = get_current_user(request)
    if not user:
        return None
    return user

# ---------- Default users ----------
DEFAULT_USERS = [
    {"username": "admin",      "password": "admin123",  "role": "admin",        "name": "Admin"},
    {"username": "doctor",     "password": "doctor123", "role": "doctor",       "name": "Dr. House"},
    {"username": "receptionist","password": "recep123", "role": "receptionist", "name": "Priya Singh"},
]

def seed_users(db: Session):
    if db.query(models.User).count() == 0:
        for u in DEFAULT_USERS:
            user = models.User(
                username=u["username"],
                password_hash=hash_password(u["password"]),
                role=u["role"]
            )
            db.add(user)
        db.commit()
