from sqlalchemy.orm import Session
from fastapi import Depends

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from jose import JWTError, jwt
from datetime import datetime, timedelta

from app.core.config import settings
from app.core.database import get_db
from app.services.user_service import create_user, authenticate_user
from app.schemas.user import UserCreate, UserResponse

router = APIRouter()

# Pydantic models for auth
class Token(BaseModel):
    access_token: str
    token_type: str

class UserLoginData(BaseModel):
    email: str
    password: str

@router.post("/register", response_model=UserResponse)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    try:
        db_user = create_user(db, user)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    access_token = create_access_token(data={"sub": db_user.email, "username": db_user.username, "sub_id": db_user.id})
    # include token in response model via header is optional; return user
    return UserResponse.model_validate(db_user)

@router.post("/login", response_model=Token)
async def login(user_data: UserLoginData, db: Session = Depends(get_db)):
    db_user = authenticate_user(db, user_data.email, user_data.password)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    access_token = create_access_token(data={
        "sub": db_user.email,
        "username": db_user.username,
        "sub_id": db_user.id  # ← Ключевое поле!
    })
    return Token(access_token=access_token, token_type="bearer")

# Helper function to create JWT tokens
def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.ALGORITHM)
    return encoded_jwt