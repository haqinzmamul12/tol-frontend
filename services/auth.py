"""Authentication business logic for telecom order lifecycle."""

from __future__ import annotations

from sqlalchemy.orm import Session

from database.models import User, get_db
from api.schemas.auth import UserCreate, UserLogin, TokenResponse, UserResponse
from database.crud import create_user, get_user_by_username, get_user_by_email, hash_password, verify_password


def register_user(user_create: UserCreate, db: Session = None) -> TokenResponse:
    """Register a new user account."""
    if db is None:
        from database.models import get_db
        db = get_db()
    
    # Check if username already exists
    existing = get_user_by_username(db, username=user_create.username)
    if existing:
        from fastapi import HTTPException
        from starlette import status
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Check if email already exists
    existing = get_user_by_email(db, email=user_create.email)
    if existing:
        from fastapi import HTTPException
        from starlette import status
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Hash password
    hashed_password = hash_password(user_create.password)
    
    # Create user
    db_user = create_user(db, username=user_create.username, email=user_create.email, hashed_password=hashed_password)
    
    # Build user response
    user_response = UserResponse(
        id=db_user.id,
        username=db_user.username,
        email=db_user.email,
        is_active=db_user.is_active,
        created_at=db_user.created_at.isoformat() if db_user.created_at else "",
    )
    
    # Build token response
    # In real app, would use JWT - for now return dummy token
    access_token = f"dummy-token-{db_user.id}"
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=user_response,
    )


def login_user(user_login: UserLogin, db: Session = None) -> TokenResponse:
    """User login authentication."""
    if db is None:
        from database.models import get_db
        db = get_db()
    
    # Find user by username
    db_user = get_user_by_username(db, username=user_login.username)
    if not db_user:
        from fastapi import HTTPException
        from starlette import status
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Verify password
    if not verify_password(user_login.password, db_user.hashed_password):
        from fastapi import HTTPException
        from starlette import status
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Build user response
    user_response = UserResponse(
        id=db_user.id,
        username=db_user.username,
        email=db_user.email,
        is_active=db_user.is_active,
        created_at=db_user.created_at.isoformat() if db_user.created_at else "",
    )
    
    # Return dummy token (in real app would use JWT)
    access_token = f"dummy-token-{db_user.id}"
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=user_response,
    )