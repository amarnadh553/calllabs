"""
calllabs/auth/checker.py
========================
RoleChecker: the single FastAPI dependency that enforces role + permission.

AUTH_ENABLED=false  → RoleChecker becomes a complete no-op. No token needed.
RBAC_ENABLED=false  → Token is still validated (user identity confirmed),
                       but role/permission checks are skipped entirely.
AUTH_ENABLED=true +
RBAC_ENABLED=true   → Full enforcement: valid token + correct role + permission.

This is the ONLY place where auth/RBAC bypass logic lives.
All dependencies.py guards call this — they never duplicate the bypass logic.
"""
# Standard library
import logging
from typing import Literal

# Third-party libraries
from fastapi import Depends, HTTPException, status


# internal imports
from calllabs.auth import config
from calllabs.auth.db_models import UserAuth
from calllabs.auth.models import UserRoles
from calllabs.auth import get_current_active_user
from calllabs.auth.permissions import (
    Perm,
    has_permission,
    has_all_permissions,
    has_any_permission,
    list_missing_permissions,
)

logger = logging.getLogger(__name__)

def _get_current_active_user():
    return get_current_active_user


# ─────────────────────────────────────────────────────────────────────────────
#  MOCK USER — returned when AUTH_ENABLED=false
#  Grants superadmin so all permission checks pass automatically.
# ─────────────────────────────────────────────────────────────────────────────

_MOCK_SUPERADMIN = UserAuth(
    username="dev_bypass",
    email="dev@calllabs.local",
    role=UserRoles.superadmin.value,
    is_disabled=False,
    hashed_password="",
)

#  ENABLED PATH  (AUTH_ENABLED=true)
if config.AUTH_ENABLED:
    class RoleChecker:
        """
        FastAPI dependency — enforces role + permission checks.

        Parameters
        ----------
        allowed_roles : list[str]
            User's role must be in this list.
            Pass UserRoles.all_roles() to allow any authenticated user.

        require_permissions : list[str] | None
            Permissions to check after role check passes.
            Default: no extra permission check beyond role.

        required_permission : str | None
            Legacy single-permission compat (merged into require_permissions).

        match : "ANY" | "ALL"
            "ALL"  → user must have EVERY listed permission (default)
            "ANY"  → user must have at least one

        deny_message : str | None
            Custom 403 detail message. Auto-generated if None.

        Usage
        -----
            # In dependencies.py:
            TESTS_WRITE = [Depends(RoleChecker(
                allowed_roles=[_SA, _ADM],
                require_permissions=[Perm.CREATE_TEST, Perm.UPDATE_TEST],
                match="ANY",
            ))]

            # In router:
            @router.post("/create_test", dependencies=TESTS_WRITE)
            async def create_test(...): ...
        """

        def __init__(
            self,
            allowed_roles: list[str],
            require_permissions: list[str] | None = None,
            required_permission: str | None = None,
            match: Literal["ANY", "ALL"] = "ALL",
            deny_message: str | None = None,
        ):
            self.allowed_roles = set(allowed_roles)
            perms = list(require_permissions or [])
            if required_permission and required_permission not in perms:
                perms.append(required_permission)
            self.require_permissions = perms
            self.match        = match
            self.deny_message = deny_message

        async def __call__(
            self,
            # current_user: UserAuth = Depends(lambda: Depends(_get_current_active_user())),
            current_user: UserAuth = Depends(_get_current_active_user()),
        ) -> UserAuth:
            # Resolve the dependency at call time
            from calllabs.auth import get_current_active_user as _gacu
            # Re-declare so FastAPI can inject it properly
            return await self._check(current_user)

        async def _check(self, current_user: UserAuth) -> UserAuth:
            role = current_user.role

            # 1. Role check
            if role not in self.allowed_roles:
                msg = (
                    self.deny_message
                    or f"Role '{role}' is not authorised. "
                       f"Required one of: {sorted(self.allowed_roles)}."
                )
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=msg)

            # 2. Superadmin wildcard — skip permission check entirely
            if not config.RBAC_ENABLED or has_permission(role, Perm.MANAGE_ALL):
                return current_user

            # 3. Permission check (only when RBAC_ENABLED=true)
            if self.require_permissions:
                if self.match == "ALL":
                    granted = has_all_permissions(role, *self.require_permissions)
                else:
                    granted = has_any_permission(role, *self.require_permissions)

                if not granted:
                    missing = list_missing_permissions(role, *self.require_permissions)
                    msg = (
                        self.deny_message
                        or f"Role '{role}' is missing permission(s): {missing}."
                    )
                    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=msg)

            return current_user

else:
    # ─────────────────────────────────────────────────────────────────────────
    #  AUTH DISABLED PATH  (AUTH_ENABLED=false)
    #  RoleChecker is a complete no-op: no token, no role, no permission check.
    #  All routes behave as if called by a superadmin.
    # ─────────────────────────────────────────────────────────────────────────

    logger.warning(
        "[CallLabs Auth] AUTH_ENABLED=false — "
        "RoleChecker is a NO-OP. All routes are OPEN. "
        "Never use this in production!"
    )
    class RoleChecker:
        """No-op RoleChecker when AUTH_ENABLED=false."""
        def __init__(
            self,
            allowed_roles=None,
            require_permissions=None,
            required_permission=None,
            match="ALL",
            deny_message=None,
        ):
            pass                                                # nothing to store
        async def __call__(self,) -> UserAuth:
            # No Depends here - we don't want to validate ANY token
            return _MOCK_SUPERADMIN                            # always pass-through


#  Convenience factory function (alternative to class instantiation)
def make_checker(
    allowed_roles: list[str],
    require_permissions: list[str] | None = None,
    match: Literal["ANY", "ALL"] = "ALL",
    deny_message: str | None = None,
) -> RoleChecker:
    """
    Convenience wrapper around RoleChecker.
    Usage:
        TESTS_READ = [Depends(make_checker([_SA, _ADM, _PAT], [Perm.VIEW_TEST]))]
    """
    return RoleChecker(
        allowed_roles=allowed_roles,
        require_permissions=require_permissions,
        match=match,
        deny_message=deny_message,
    )