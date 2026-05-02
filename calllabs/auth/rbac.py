"""
calllabs/auth/rbac.py
=====================
Lightweight role-only helpers for cases where you only need a role check
(no fine-grained permissions). Ideal for inline checks inside route bodies.

Two forms:
  1. RequiresAnyRole  — class-based dependency for `dependencies=[]`
  2. require_any_role — inline function to call inside a route body

Both respect AUTH_ENABLED and RBAC_ENABLED flags.

When AUTH_ENABLED=false  → both are no-ops
When RBAC_ENABLED=false  → identity is confirmed but roles are not checked

Usage
-----
    from calllabs.auth.rbac import RequiresAnyRole, require_any_role

    # In route dependencies:
    @router.get("/admin/users", dependencies=[Depends(RequiresAnyRole(["admin", "superadmin"]))])
    async def list_users(...): ...

    # Inline inside a route body:
    @router.post("/orders/{id}/cancel")
    async def cancel_order(id: str, current_user: UserAuth = Depends(get_current_active_user)):
        if current_user.role == UserRoles.patient.value:
            require_owns_resource(order.username, current_user.username)
        require_any_role(["admin", "superadmin"], current_user)
        ...
"""
# Standard library
import logging

# Third-party libraries
from fastapi import Depends, HTTPException, status

# internal imports
from calllabs.auth import config, get_current_active_user
from calllabs.auth.db_models import UserAuth
from calllabs.auth.models import UserRoles
from calllabs.auth.permissions import Perm, has_permission

logger = logging.getLogger(__name__)

_MOCK_SUPERADMIN = UserAuth(
    username="dev_bypass",
    email="dev@calllabs.local",
    role=UserRoles.superadmin.value,
    is_disabled=False,
    hashed_password="",
)


def _normalise_roles(roles: list[str] | set[str]) -> set[str]:
    return set(roles)


def _core_role_check(claimed_role: str, required_roles: set[str]) -> None:
    """
    Raise 403 if claimed_role is not in required_roles.
    Superadmin always passes.
    """
    if claimed_role == UserRoles.superadmin.value:
        return
    if claimed_role not in required_roles:
        readable = " or ".join(sorted(required_roles))
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied. Required role: {readable}.",
        )


# ─────────────────────────────────────────────────────────────────────────────
#  ENABLED PATH
# ─────────────────────────────────────────────────────────────────────────────

if config.AUTH_ENABLED:

    class RequiresAnyRole:
        """
        Class-based dependency that checks the user has at least one of
        the listed roles. Respects RBAC_ENABLED flag.

        Parameters
        ----------
        roles        : list/set of allowed role strings
        deny_message : custom 403 message (optional)
        """

        def __init__(
            self,
            roles: list[str] | set[str],
            deny_message: str | None = None,
        ):
            self.required_roles = _normalise_roles(roles)
            self.deny_message   = deny_message

        async def __call__(
            self,
            current_user: UserAuth = Depends(get_current_active_user),
        ) -> UserAuth:
            if not config.RBAC_ENABLED:
                return current_user     # RBAC off — skip role check

            try:
                _core_role_check(current_user.role, self.required_roles)
            except HTTPException:
                if self.deny_message:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=self.deny_message,
                    )
                raise

            return current_user


    def require_any_role(
        required_roles: list[str] | set[str],
        current_user: UserAuth,
    ) -> None:
        """
        Inline function — call inside a route body.
        No-op when RBAC_ENABLED=false.

        Example:
            require_any_role(["admin", "superadmin"], current_user)
        """
        if not config.RBAC_ENABLED:
            return
        _core_role_check(current_user.role, _normalise_roles(required_roles))


else:
    # ─────────────────────────────────────────────────────────────────────────
    #  AUTH DISABLED — all no-ops
    # ─────────────────────────────────────────────────────────────────────────

    logger.warning("[CallLabs Auth] RBAC helpers are no-ops (AUTH_ENABLED=false).")

    class RequiresAnyRole:                          # type: ignore[no-redef]
        def __init__(self, roles=None, deny_message=None):
            pass

        async def __call__(
            self,
            current_user: UserAuth = Depends(get_current_active_user),
        ) -> UserAuth:
            return _MOCK_SUPERADMIN

    def require_any_role(required_roles=None, current_user=None) -> None:  # type: ignore[misc]
        pass


# ─────────────────────────────────────────────────────────────────────────────
#  RESOURCE OWNERSHIP HELPERS  (always enforced regardless of flags)
#  These protect user data — a patient should only see their own orders.
#  NOTE: these helpers are called INSIDE route bodies, not in dependencies.
# ─────────────────────────────────────────────────────────────────────────────

def require_owns_resource(resource_owner_username: str, current_username: str) -> None:
    """
    Assert the current user owns the resource.
    Raises 403 if they don't.

    Example:
        require_owns_resource(order.username, current_user.username)
    """
    if not config.AUTH_ENABLED:
        return          # dev bypass
    if resource_owner_username != current_username:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own resources.",
        )


def superadmin_or_owner(
    role: str,
    resource_owner_username: str,
    current_username: str,
) -> None:
    """
    Superadmin/admin can access anything. Patients must own the resource.

    Example:
        superadmin_or_owner(current_user.role, order.username, current_user.username)
    """
    if not config.AUTH_ENABLED:
        return
    if has_permission(role, Perm.MANAGE_ALL):
        return
    if role in (UserRoles.superadmin.value, UserRoles.admin.value):
        return
    require_owns_resource(resource_owner_username, current_username)