from sqlalchemy.orm import Session
from fastapi import Depends

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthCredentials
from pydantic import BaseModel
from typing import Optional
from jose import JWTError, jwt
from datetime import datetime, timedelta

from app.core.config import settings
from app.core.database import get_db
from app.services.user_service import create_user, authenticate_user, get_user_by_id
from app.schemas.user import UserCreate, UserResponse
from app.models.user import User
from app.models.role import RoleEnum

router = APIRouter()

security = HTTPBearer()

# Pydantic models for auth
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class UserLoginData(BaseModel):
    email: str
    password: str

class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[int] = None
    username: Optional[str] = None
    role: Optional[str] = None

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
    
    role_name = db_user.role.name if db_user.role else "user"
    
    access_token = create_access_token(data={
        "sub": db_user.email,
        "username": db_user.username,
        "sub_id": db_user.id,
        "role": role_name
    })
    
    refresh_token = create_refresh_token(data={
        "sub": db_user.email,
        "sub_id": db_user.id
    })
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer"
    )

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


def create_refresh_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.ALGORITHM)
    return encoded_jwt


async def get_current_user(
    credentials: HTTPAuthCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    token = credentials.credentials
    
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        user_id: int = payload.get("sub_id")
        
        if email is None or user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        token_data = TokenData(email=email, user_id=user_id)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    user = db.query(User).filter(User.id == token_data.user_id).first()
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    return user


async def get_admin_user(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.role or current_user.role.name != RoleEnum.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


def require_role(required_role: str):
    async def check_role(current_user: User = Depends(get_current_user)) -> User:
        if not current_user.role or current_user.role.name != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{required_role}' required"
            )
        return current_user
    return check_role


@router.post("/refresh", response_model=TokenResponse)
async def refresh_access_token(
    credentials: HTTPAuthCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    token = credentials.credentials
    
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        user_id: int = payload.get("sub_id")
        
        if email is None or user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    role_name = user.role.name if user.role else "user"
    
    new_access_token = create_access_token(data={
        "sub": user.email,
        "username": user.username,
        "sub_id": user.id,
        "role": role_name
    })
    
    return TokenResponse(access_token=new_access_token, token_type="bearer")