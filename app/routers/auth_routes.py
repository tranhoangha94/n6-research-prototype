from fastapi import APIRouter, HTTPException, status

from app.auth import create_access_token, hash_password, verify_password
from app.database import users_db
from app.models import Token, UserCreate, UserLogin

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=Token, status_code=status.HTTP_201_CREATED)
def signup(payload: UserCreate):
    if payload.email in users_db:
        raise HTTPException(status_code=400, detail="Email đã tồn tại")
    users_db[payload.email] = {
        "email": payload.email,
        "hashed_password": hash_password(payload.password),
    }
    return Token(access_token=create_access_token(payload.email))


@router.post("/login", response_model=Token)
def login(payload: UserLogin):
    user = users_db.get(payload.email)
    if not user or not verify_password(payload.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Sai email hoặc mật khẩu")
    return Token(access_token=create_access_token(payload.email))
