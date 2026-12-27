from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.schemas.auth import UserCreate, UserLogin, TokenResponse
from database.models import get_db
from services.auth import register_user, login_user


router = APIRouter(tags=["authentication"])


@router.post("/register", response_model=TokenResponse)
def register(user_create: UserCreate, db: Session = Depends(get_db)):
    """Register a new user endpoint."""
    return register_user(user_create, db)


@router.post("/login", response_model=TokenResponse)
def login(user_login: UserLogin, db: Session = Depends(get_db)):
    """User login endpoint."""
    return login_user(user_login, db)