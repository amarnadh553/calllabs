"""
calllabs/auth/decorators.py
============================
Optional inline permission decorators for per-object / conditional checks
INSIDE route or service bodies (not at route registration time).

These respect AUTH_ENABLED. When disabled, all decorators are no-ops.

Usage
-----
    from calllabs.auth.decorators import require_permission, require_owns_resource

    # Protect a helper function:
    @require_permission(Perm.UPLOAD_REPORT)
    async def upload_report_file(current_user: UserAuth, ...):
        ...

    # Inline ownership check:
    @router.delete("/orders/{id}/cancel", dependencies=ORDERS_CANCEL_OWN)
    async def cancel_order(id: str, current_user: UserAuth = Depends(get_current_active_user)):
        order = get_order(id)
        # Admin can cancel any; patient can only cancel their own
        if current_user.role == UserRoles.patient.value:
            require_owns_resource(order.username, current_user.username)
        ...
"""
# Standard library
from functools import wraps

# Third-party libraries
from fastapi import HTTPException, status

# internal imports
from calllabs.auth import config
from calllabs.auth.db_models import UserAuth
from calllabs.auth.permissions import Perm, has_permission, has_any_permission


def require_permission(permission: str, message: str | None = None):
    """
    Decorator: first arg of the decorated function must be a UserAuth.
    No-op when AUTH_ENABLED=false.

    Example:
        @require_permission(Perm.UPLOAD_REPORT)
        async def upload_file(current_user: UserAuth, file: ...):
            ...
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(current_user: UserAuth, *args, **kwargs):
            if config.AUTH_ENABLED and config.RBAC_ENABLED:
                if not has_permission(current_user.role, permission):
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=message or f"Permission denied: '{permission}' required.",
                    )
            return await func(current_user, *args, **kwargs)
        return wrapper
    return decorator

def require_any_permission(*permissions: str, message: str | None = None):
    """
    Decorator: passes if the user has ANY of the listed permissions.
    No-op when AUTH_ENABLED=false or RBAC_ENABLED=false.
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(current_user: UserAuth, *args, **kwargs):
            if config.AUTH_ENABLED and config.RBAC_ENABLED:
                if not has_any_permission(current_user.role, *permissions):
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=message or f"Permission denied. Required any of: {list(permissions)}.",
                    )
            return await func(current_user, *args, **kwargs)
        return wrapper
    return decorator

def require_owns_resource(resource_owner_username: str, current_username: str) -> None:
    """
    Inline ownership assert. Raises 403 if current_username != resource_owner_username.
    No-op when AUTH_ENABLED=false.

    Example:
        require_owns_resource(order.username, current_user.username)
    """
    if not config.AUTH_ENABLED:
        return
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
    Admin/superadmin can access anything. Others must own the resource.
    No-op when AUTH_ENABLED=false.

    Example:
        superadmin_or_owner(current_user.role, order.username, current_user.username)
    """
    if not config.AUTH_ENABLED:
        return
    if has_permission(role, Perm.MANAGE_ALL):
        return
    require_owns_resource(resource_owner_username, current_username)
