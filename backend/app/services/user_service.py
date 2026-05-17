from sqlalchemy.orm import Session
from passlib.context import CryptContext
from app.models.user import User
from app.schemas.user import UserCreate
from app.models.role import Role
from typing import Optional

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_user(db: Session, user_data: UserCreate) -> User:
    """Create user and assign role if provided. Raises ValueError if role_id invalid."""
    hashed_pw = hash_password(user_data.password)

    role_id = getattr(user_data, 'role_id', None)
    role_obj = None
    if role_id is not None:
        role_obj = db.query(Role).filter(Role.id == role_id).first()
        if not role_obj:
            raise ValueError("Invalid role_id")

    # If no role provided, try to find default 'user' role
    if role_obj is None:
        role_obj = db.query(Role).filter(Role.name == 'user').first()

    db_user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hashed_pw,
        role_id=role_obj.id if role_obj else None
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user

def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()