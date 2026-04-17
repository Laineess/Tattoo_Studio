"""
app/schemas/auth.py
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole


class LoginRequest(BaseModel):
    email:    EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token:  str
    refresh_token: str
    token_type:    str = "bearer"
    user: "UserRead"


class UserCreate(BaseModel):
    email:     EmailStr
    password:  str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=2, max_length=150)
    role:      UserRole = UserRole.VIEWER


class UserRead(BaseModel):
    id:        int
    email:     str
    full_name: str
    role:      UserRole
    is_active: bool
    last_login: Optional[datetime]

    class Config:
        from_attributes = True


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    token:    str
    password: str = Field(..., min_length=8)


TokenResponse.model_rebuild()
