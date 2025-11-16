"""
Schemas Pydantic per User e autenticazione.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class UserCreate(BaseModel):
    """Schema per registrazione utente."""

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    full_name: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "securepassword123",
                "full_name": "Mario Rossi",
            }
        }


class UserLogin(BaseModel):
    """Schema per login."""

    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Schema risposta utente (senza password)."""

    id: int
    email: str
    full_name: Optional[str]
    is_active: bool
    tier: str
    credits_remaining: int
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    """Schema JWT token."""

    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserUpdate(BaseModel):
    """Schema per aggiornamento profilo."""

    full_name: Optional[str] = None
    preferred_language: Optional[str] = None
    timezone: Optional[str] = None
