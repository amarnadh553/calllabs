"""
calllabs/auth/__init__.py
=========================
Core auth functions: token creation, user lookup, FastAPI dependencies.

When AUTH_ENABLED=false:
  - get_current_user()        → returns mock superadmin, no token required
  - get_current_active_user() → returns mock superadmin, no checks

When AUTH_ENABLED=true:
  - get_current_user()        → validates JWT, looks up user in DB
  - get_current_active_user() → additionally checks is_disabled=False
"""

# Standard library
import logging
from datetime import datetime, timedelta, timezone
from typing import Annotated

# Third-party libraries
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

# internal imports
from calllabs.auth import config
from calllabs.auth.db_models import UserAuth, Token
from calllabs.auth.models import UserRoles
from calllabs.models.schemas.auth import User
from calllabs.utils.database import get_db

logger = logging.getLogger(__name__)

# Cryptography and JWT setup
pwd_context   = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/calllabs/authenticate/token",
    auto_error=config.AUTH_ENABLED,   # ← only raises if auth is on
)

# Mock superadmin (returned when AUTH_ENABLED=false)
_MOCK_SUPERADMIN = UserAuth(
    username="dev_bypass",
    email="dev@calllabs.local",
    role=UserRoles.superadmin.value,
    is_disabled=False,
    hashed_password="",
)


#  PASSWORD HELPERS 
def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def hash_password(plain: str) -> str:
    return pwd_context.hash(plain)

#  TOKEN CREATION
def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    payload = data.copy()
    payload["type"] = "access"
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES))
    payload["exp"] = expire
    return jwt.encode(payload, config.JWT_SECRET_KEY, algorithm=config.JWT_ALGORITHM)

def create_refresh_token(data: dict) -> str:
    payload = data.copy()
    payload["type"] = "refresh"
    expire = datetime.now(timezone.utc) + timedelta(days=config.REFRESH_TOKEN_EXPIRE_DAYS)
    payload["exp"] = expire
    return jwt.encode(payload, config.JWT_SECRET_KEY, algorithm=config.JWT_ALGORITHM)

# Keep the old name for backwards compatibility
def create_token(data: dict, expires_delta: timedelta | None = None) -> str:
    return create_access_token(data, expires_delta)


#  USER AUTHENTICATION  (username + password)
def authenticate_user(db: Session, username: str, password: str):
    """
    Verify username + password. Returns the User ORM object or False.
    Called by the /token endpoint.
    """
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    if user.is_disabled:
        return False
    return user

#  FASTAPI DEPENDENCIES
if config.AUTH_ENABLED:

    async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: Session = Depends(get_db),) -> UserAuth:
        """
        Validate JWT and return the authenticated UserAuth object.
        Raises 401 on any token error.
        """
        credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                                              detail="Could not validate credentials. Please log in again.",
                                              headers={"WWW-Authenticate": "Bearer"},
                                              )
        try:
            payload = jwt.decode(
                token,
                config.JWT_SECRET_KEY,
                algorithms=[config.JWT_ALGORITHM],
            )
            username: str = payload.get("sub")
            token_type: str = payload.get("type", "access")
            if username is None:
                raise credentials_exception
            if token_type != "access":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Refresh token cannot be used as access token.",
                    headers={"WWW-Authenticate": "Bearer"},)
        except JWTError as exc:
            logger.debug("[CallLabs Auth] JWT error: %s", exc)
            raise credentials_exception
        user = db.query(User).filter(User.username == username).first()
        if user is None:
            raise credentials_exception
        return UserAuth.model_validate(user)
    
    async def get_current_active_user(
        current_user: Annotated[UserAuth, Depends(get_current_user)],
    ) -> UserAuth:
        """Additional check: user must not be disabled."""
        if current_user.is_disabled:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This account has been disabled. Contact support.",
            )
        return current_user

else:
    #  AUTH DISABLED - no token required anywhere
    logger.warning(
        "[CallLabs Auth] AUTH_ENABLED=false — "
        "get_current_user() returns mock superadmin. "
        "No JWT validation. NEVER use in production!"
    )

    async def get_current_user(
        token: str | None = Depends(oauth2_scheme),
        db: Session = Depends(get_db),
    ) -> UserAuth:
        """Auth disabled — return mock superadmin without validating token."""
        return _MOCK_SUPERADMIN

    async def get_current_active_user(
        current_user: UserAuth = Depends(get_current_user),
    ) -> UserAuth:
        """Auth disabled — pass through."""
        return _MOCK_SUPERADMIN

#  REFRESH TOKEN VALIDATOR
async def validate_refresh_token(token: str, db: Session) -> tuple:
    """
    Validate a refresh token and return (User, token).
    Used by the /refresh endpoint.
    """
    try:
        payload = jwt.decode(
            token,
            config.JWT_SECRET_KEY,
            algorithms=[config.JWT_ALGORITHM],
        )
        username = payload.get("sub")
        token_type = payload.get("type")
        if not username:
            raise HTTPException(status_code=401, detail="Invalid token payload: missing sub")
        if token_type != "refresh":
            raise HTTPException(status_code=401, detail="Not a refresh token")
    except JWTError as exc:
        raise HTTPException(status_code=401, detail=f"Invalid refresh token: {exc}")
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user, token