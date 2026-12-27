from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Literal, Optional


class UserCreate(BaseModel):
    """Register request schema."""
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(min_length=5, max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    """Login request schema."""
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=128)


class UserResponse(BaseModel):
    """User response schema."""
    id: int
    username: str
    email: str
    is_active: bool = True
    created_at: str

    model_config = {
        "from_attributes": True
    }


class TokenResponse(BaseModel):
    """Authentication response schema."""

    access_token: str
    token_type: str = "bearer"
    user: UserResponse