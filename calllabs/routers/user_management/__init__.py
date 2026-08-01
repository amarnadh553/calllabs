from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, Request, Query

from calllabs.utils.database import get_db
from calllabs.auth import get_current_active_user
from calllabs.auth.db_models import UserAuth
from calllabs.auth.dependencies import (
    USERS_PROFILE_READ,
    USERS_PROFILE_UPDATE,
    USERS_PROFILE_DELETE,
    USERS_READ,
    USERS_DISABLE,
    USERS_ENABLE,
    USERS_DELETE,
    USERS_CREATE
)

from calllabs.services.user_management import UserService
from calllabs.models.user_management.user_management import UserProfileUpdate
from calllabs.models.auth.auth_models import UserSignUp, CreateUser

router = APIRouter(prefix="/users", tags=["Users Management"])


# ============================================================================
# Current User APIs
# ============================================================================

@router.get("/me", dependencies=USERS_PROFILE_READ)
async def get_my_profile(db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = UserService(db)
    return await service.get_my_profile(current_user)

@router.put("/me", dependencies=USERS_PROFILE_UPDATE)
async def update_my_profile(request: UserProfileUpdate, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = UserService(db)
    return await service.update_my_profile(request, current_user)

@router.delete("/me", dependencies=USERS_PROFILE_DELETE)
async def soft_delete_my_profile(db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = UserService(db)
    return await service.delete_my_profile(current_user)


# ============================================================================
# Admin APIs (STATIC ROUTES FIRST)
# ============================================================================
@router.post("/", summary="Create User", dependencies=USERS_CREATE)
async def create_user(request: CreateUser, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = UserService(db)
    return await service.create_user(request, current_user)

@router.get("/", summary="Get all users", dependencies=USERS_READ)
async def get_all_users(request: Request, page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100), search: str | None = Query(None), db: Session = Depends(get_db)):
    service = UserService(db)
    return await service.get_all_users(request=request, page=page, limit=limit, search=search,)

@router.get("/roles-summary", summary="Get users grouped by role", dependencies=USERS_READ)
async def get_group_users_by_role(request: Request, db: Session = Depends(get_db)):
    service = UserService(db)
    return await service.get_users_by_role(request)

# ============================================================================
# Dynamic Routes (ALWAYS KEEP THESE LAST)
# ============================================================================

@router.get("/{username}", summary="Get user by username", dependencies=USERS_READ)
async def get_user_by_username(request: Request, username: str, db: Session = Depends(get_db)):
    service = UserService(db)
    return await service.get_user_by_username(request=request, username=username)

@router.patch("/{username}/disable", summary="Disable user", dependencies=USERS_DISABLE)
async def disable_user(request: Request, username: str, db: Session = Depends(get_db)):
    service = UserService(db)
    return await service.disable_user(request=request, username=username)

@router.patch("/{username}/enable", summary="Enable user", dependencies=USERS_ENABLE)
async def enable_user(request: Request, username: str, db: Session = Depends(get_db)):
    service = UserService(db)
    return await service.enable_user(request=request, username=username)

@router.delete("/{username}/delete", summary="Hard Delete User", dependencies=USERS_DELETE)
async def hard_delete_user(request: Request, username: str, db: Session = Depends(get_db)):
    service = UserService(db)
    return await service.delete_user(request=request, username=username,)