"""
calllabs/auth/db_models.py
==========================
Pydantic models used by the auth layer.
These are NOT SQLAlchemy models — they are lightweight data containers
used in JWT payloads, dependency returns, and token responses.
"""

# Standard library
from typing import Optional

# Third-party libraries
from pydantic import BaseModel, ConfigDict


class UserAuth(BaseModel):
    """
    Represents the currently authenticated user.
    Populated from the JWT payload and DB lookup inside get_current_user().
    """
    username:        str
    email:           str
    role:            str
    is_disabled:     Optional[bool] = False
    hashed_password: str
    model_config = ConfigDict(from_attributes=True)


class TokenPayload(BaseModel):
    """Contents embedded in the JWT."""
    sub:  str           # username
    role: str           # user role
    type: str           # 'access' | 'refresh'


class Token(BaseModel):
    """Response model for /token and /login endpoints."""
    access_token:  Optional[str] = None
    refresh_token: Optional[str] = None
    token_type:    str = "bearer"
    role:          Optional[str] = None
    username:      Optional[str] = None