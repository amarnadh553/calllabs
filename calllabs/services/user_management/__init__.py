from sqlalchemy import text
from sqlalchemy.orm import Session

from calllabs.sql.config.queries import USER_QUERIES
from calllabs.utils import generic_output_formatter
from calllabs.utils.messages.user_management_messages import UserMessages
from calllabs.telemetry import trace_calls
from calllabs.utils.utilities import get_password_hash
from calllabs.exceptions import ConflictException, NotFoundException



class UserService:

    def __init__(self, db: Session):
        self.db = db

    # ============================================================================
    # Current User APIs
    # ============================================================================

    @generic_output_formatter(failed_message=UserMessages.USER_NOT_FOUND, message=UserMessages.USER_FETCHED)
    @trace_calls
    async def get_my_profile(self, current_user):
        result = self.db.execute(text(USER_QUERIES["get_my_profile"]), {"username": current_user.username}).fetchone()
        if not result:
            raise NotFoundException(UserMessages.USER_NOT_FOUND)
        return dict(result._mapping)

    @generic_output_formatter(failed_message=UserMessages.FAILED_UPDATE_USER, message=UserMessages.USER_UPDATED)
    @trace_calls
    async def update_my_profile(self, request, current_user):
        try:
            params = {"username": current_user.username, **request.model_dump(exclude_unset=True)}
            result = self.db.execute(text(USER_QUERIES["update_my_profile"]), params).fetchone()
            if not result:
                raise NotFoundException(UserMessages.USER_NOT_FOUND)
            self.db.commit()
            return dict(result._mapping)
        except Exception:
            self.db.rollback()
            raise

    @generic_output_formatter(failed_message=UserMessages.FAILED_DELETE_USER_SOFT, message=UserMessages.USER_DELETED_SOFT)
    @trace_calls
    async def delete_my_profile(self, current_user):
        try:
            result = self.db.execute(text(USER_QUERIES["delete_my_profile"]), {"username": current_user.username}).fetchone()
            if not result:
                raise NotFoundException(UserMessages.USER_NOT_FOUND)
            self.db.commit()
            return dict(result._mapping)
        except Exception:
            self.db.rollback()
            raise


    # ============================================================================
    # Admin APIs (STATIC ROUTES FIRST)
    # ============================================================================
    @generic_output_formatter(failed_message=UserMessages.FAILED_CREATE_USER, message=UserMessages.USER_CREATED)
    @trace_calls
    async def create_user(self, request, current_user):
        try:
            existing = self.db.execute(text(USER_QUERIES["check_existing_user"]),
            {
                "username": request.username,
                "email": request.email,
                "phone_number": request.phone_number,
            }).fetchone()

            if existing:
                if existing.username == request.username:
                    raise ConflictException("Username already exists.")

                if existing.email == request.email:
                    raise ConflictException("Email already exists.")

                if existing.phone_number == request.phone_number:
                    raise ConflictException("Phone number already exists.")
                
            data = request.model_dump()
            data["hashed_password"] = get_password_hash(data.pop("password"))
            data["created_by"] = current_user.username
            data["updated_by"] = current_user.username
            result = self.db.execute(text(USER_QUERIES["create_user"]), data).fetchone()
            self.db.commit()
            return dict(result._mapping)
        except Exception:
            self.db.rollback()
            raise

    @generic_output_formatter(failed_message=UserMessages.FAILED_GET_USERS, message=UserMessages.USERS_FETCHED)
    @trace_calls
    async def get_all_users(self, request, page: int, limit: int, search: str | None):
        offset = (page - 1) * limit
        params = {"search": f"%{search}%" if search else None, "limit": limit, "offset": offset}
        users = self.db.execute(text(USER_QUERIES["get_all_users"]), params).fetchall()
        total = self.db.execute(text(USER_QUERIES["count_users"]), params).scalar()
        return {
            "page": page,
            "limit": limit,
            "total": total,
            "users": [dict(row._mapping) for row in users],
        }
    
    @generic_output_formatter(failed_message=UserMessages.FAILED_GET_USER_ROLES, message=UserMessages.USER_ROLES_FETCHED)
    @trace_calls
    async def get_users_by_role(self, request):
        result = self.db.execute(text(USER_QUERIES["get_users_by_role"])).fetchall()
        if not result:
            raise NotFoundException(UserMessages.DATA_NOT_FOUND)
        return [dict(row._mapping) for row in result]


    
    # ============================================================================
    # Dynamic Routes (ALWAYS KEEP THESE LAST)
    # ============================================================================
    @generic_output_formatter(failed_message=UserMessages.FAILED_GET_USER, message=UserMessages.USER_FETCHED)
    @trace_calls
    async def get_user_by_username(self, request, username: str):
        result = self.db.execute(text(USER_QUERIES["get_user_by_username"]), {"username": username}).fetchone()
        if not result:
            raise NotFoundException(UserMessages.USER_NOT_FOUND)
        return dict(result._mapping)

    @generic_output_formatter(failed_message=UserMessages.FAILED_DISABLE_USER, message=UserMessages.USER_DISABLED)
    @trace_calls
    async def disable_user(self, request, username):
        try:
            result = self.db.execute(text(USER_QUERIES["disable_user"]), {"username": username}).fetchone()
            if not result:
                raise NotFoundException(UserMessages.USER_NOT_FOUND)
            self.db.commit()
            return dict(result._mapping)
        except Exception:
            self.db.rollback()
            raise

    @generic_output_formatter(failed_message=UserMessages.FAILED_ENABLE_USER, message=UserMessages.USER_ENABLED)
    @trace_calls
    async def enable_user(self, request, username):
        try:
            result = self.db.execute(text(USER_QUERIES["enable_user"]), {"username": username}).fetchone()
            if not result:
                raise NotFoundException(UserMessages.USER_NOT_FOUND)
            self.db.commit()
            return dict(result._mapping)
        except Exception:
            self.db.rollback()
            raise

    @generic_output_formatter(failed_message=UserMessages.FAILED_DELETE_USER, message=UserMessages.USER_DELETED)
    @trace_calls
    async def delete_user(self, request, username):
        try:
            result = self.db.execute(text(USER_QUERIES["delete_user"]), {"username": username}).fetchone()
            if not result:
                raise NotFoundException(UserMessages.USER_NOT_FOUND)
            self.db.commit()
            return dict(result._mapping)
        except Exception:
            self.db.rollback()
            raise

    