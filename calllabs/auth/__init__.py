from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from calllabs.auth.db_models import UserAuth
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
# from calllabs.auth.data import refresh_tokens
from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi import Header
from sqlalchemy.orm import Session
from calllabs.models.schemas.auth import User
from calllabs.utils.database import get_db
from calllabs.auth.permissions import ROLE_RESPONSIBILITIES
from calllabs.auth.config import UserRoles


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/calllabs/authenticate/token")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = "hdhfh5jdnb7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"

def get_user(db, username: str):
    if username in db:
        user = db[username]
        return UserAuth(**user)

def authenticate_user(db: Session, username: str, password: str):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return False
    if not pwd_context.verify(password, user.hashed_password):
        return False
    if user.is_disabled:
        return False
    return user

def create_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_token_from_header(authorization: str = Header(...)):
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Invalid authentication scheme")
    return token

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: Session = Depends(get_db)):
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials",headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_user(current_user: Annotated[UserAuth, Depends(get_current_user)]):
    if current_user.is_disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user



class RoleChecker:
    def __init__(self, allowed_roles=None, required_permission=None):
        self.allowed_roles = allowed_roles or []
        self.required_permission = required_permission

    def __call__(self, user: UserAuth = Depends(get_current_active_user)):
        # 🚨 If user is superadmin, always allow
        if user.role == UserRoles.superadmin.value:
            return True

        # 1️⃣ Check allowed roles
        if self.allowed_roles and user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user.role}' not authorized for this action."
            )

        # 2️⃣ Check specific permission if required
        if self.required_permission:
            role_perms = ROLE_RESPONSIBILITIES.get(user.role, {})
            if not role_perms.get(self.required_permission, False):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Permission '{self.required_permission}' denied for role: {user.role}"
                )

        return True

async def validate_refresh_token(token: str, db: Session) -> tuple[User, str]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        role = payload.get("role")
        if not username or not role:
            raise HTTPException(status_code=401, detail="Invalid token payload")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user, token