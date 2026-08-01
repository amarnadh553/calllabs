"""
calllabs/auth/permissions.py
============================
Single source of truth for ALL permissions in the system.

How to extend:
    1. Add a constant to Perm
    2. Add it to the relevant roles in ROLE_PERMISSIONS
    3. Create a guard in dependencies.py

Permission naming convention:
    can_<verb>_<resource>
    e.g.  can_create_test, can_view_all_orders
"""

from calllabs.auth.models import UserRoles


# ─────────────────────────────────────────────────────────────────────────────
#  PERMISSION CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────

class Perm:

    # ── User Management ─────────────────────────────────────────────────────────────────
    VIEW_OWN_PROFILE = "can_view_own_profile"
    UPDATE_OWN_PROFILE = "can_update_own_profile"
    DELETE_OWN_PROFILE = "can_delete_own_profile"

    CREATE_USER = "can_create_user"
    VIEW_ALL_USERS = "can_view_all_users"
    UPDATE_ANY_USER = "can_update_any_user"
    DISABLE_USER = "can_disable_user"
    ENABLE_USER = "can_enable_user"
    DELETE_USER = "can_delete_user"

    VIEW_ALL_USERS = "can_view_all_users"

    DISABLE_USER = "can_disable_user"
    

    # ── Tests ─────────────────────────────────────────────────────────────────
    VIEW_TEST    = "can_view_test"
    CREATE_TEST  = "can_create_test"
    UPDATE_TEST  = "can_update_test"
    DELETE_TEST  = "can_delete_test"

    # ── Categories ────────────────────────────────────────────────────────────
    VIEW_CATEGORY   = "can_view_category"
    CREATE_CATEGORY = "can_create_category"
    UPDATE_CATEGORY = "can_update_category"
    DELETE_CATEGORY = "can_delete_category"

    # ── Packages ──────────────────────────────────────────────────────────────
    VIEW_PACKAGE   = "can_view_package"
    CREATE_PACKAGE = "can_create_package"
    UPDATE_PACKAGE = "can_update_package"
    DELETE_PACKAGE = "can_delete_package"

    # ── Cart ──────────────────────────────────────────────────────────────────
    MANAGE_OWN_CART = "can_manage_own_cart"

    # ── Orders ────────────────────────────────────────────────────────────────
    CHECKOUT          = "can_checkout"
    VIEW_OWN_ORDERS   = "can_view_own_orders"
    VIEW_ALL_ORDERS   = "can_view_all_orders"
    UPDATE_ORDER      = "can_update_order"
    CANCEL_OWN_ORDER  = "can_cancel_own_order"
    CANCEL_ANY_ORDER  = "can_cancel_any_order"
    UPDATE_PAYMENT    = "can_update_payment"

    # ── Reports ───────────────────────────────────────────────────────────────
    VIEW_OWN_REPORTS = "can_view_own_reports"
    VIEW_ALL_REPORTS = "can_view_all_reports"
    UPLOAD_REPORT    = "can_upload_report"

    # ── Coupons ───────────────────────────────────────────────────────────────
    VIEW_ACTIVE_COUPONS  = "can_view_active_coupons"
    VALIDATE_COUPON      = "can_validate_coupon"
    APPLY_COUPON         = "can_apply_coupon"
    VIEW_OWN_COUPON_HIST = "can_view_own_coupon_history"
    CREATE_COUPON        = "can_create_coupon"
    UPDATE_COUPON        = "can_update_coupon"
    DELETE_COUPON        = "can_delete_coupon"
    VIEW_ALL_COUPONS     = "can_view_all_coupons"
    TOGGLE_COUPON        = "can_toggle_coupon"

    # ── Users (admin tools) ───────────────────────────────────────────────────
    # VIEW_ALL_USERS  = "can_view_all_users"
    # UPDATE_ANY_USER = "can_update_any_user"
    # DISABLE_USER    = "can_disable_user"

    # ── System wildcard ───────────────────────────────────────────────────────
    MANAGE_ALL = "can_manage_all"   # superadmin only — bypasses all checks


# ─────────────────────────────────────────────────────────────────────────────
#  ROLE → PERMISSION MAP
# ─────────────────────────────────────────────────────────────────────────────

ROLE_PERMISSIONS: dict[str, set[str]] = {

    UserRoles.superadmin.value: {
        Perm.MANAGE_ALL,

        # Tests
        Perm.VIEW_TEST,
        Perm.CREATE_TEST,
        Perm.UPDATE_TEST,
        Perm.DELETE_TEST,
        
        # Categories
        Perm.VIEW_CATEGORY,
        Perm.CREATE_CATEGORY,
        Perm.UPDATE_CATEGORY,
        Perm.DELETE_CATEGORY,

        # Packages
        Perm.VIEW_PACKAGE,
        Perm.CREATE_PACKAGE,
        Perm.UPDATE_PACKAGE,
        Perm.DELETE_PACKAGE,

        # Car
        Perm.MANAGE_OWN_CART,

        # Orders
        Perm.CHECKOUT,
        Perm.VIEW_OWN_ORDERS,
        Perm.VIEW_ALL_ORDERS,
        Perm.UPDATE_ORDER,
        Perm.CANCEL_OWN_ORDER,
        Perm.CANCEL_ANY_ORDER,
        Perm.UPDATE_PAYMENT,

        # Reports
        Perm.VIEW_OWN_REPORTS,
        Perm.VIEW_ALL_REPORTS,
        Perm.UPLOAD_REPORT,

        # Coupons
        Perm.VIEW_ACTIVE_COUPONS,
        Perm.VALIDATE_COUPON,
        Perm.APPLY_COUPON,
        Perm.VIEW_OWN_COUPON_HIST,
        Perm.VIEW_ALL_COUPONS,
        Perm.CREATE_COUPON,
        Perm.UPDATE_COUPON,
        Perm.DELETE_COUPON,
        Perm.TOGGLE_COUPON,

        # Users
        Perm.VIEW_ALL_USERS,
        Perm.UPDATE_ANY_USER,
        Perm.DISABLE_USER,

        # Profile
        Perm.VIEW_OWN_PROFILE,
        Perm.UPDATE_OWN_PROFILE,
        Perm.DELETE_OWN_PROFILE,

    },

    UserRoles.admin.value: {
        # Tests
        Perm.VIEW_TEST,
        Perm.CREATE_TEST,
        Perm.UPDATE_TEST,
        Perm.DELETE_TEST,

        # Categories
        Perm.VIEW_CATEGORY,
        Perm.CREATE_CATEGORY,
        Perm.UPDATE_CATEGORY,
        Perm.DELETE_CATEGORY,

        # Packages
        Perm.VIEW_PACKAGE,
        Perm.CREATE_PACKAGE,
        Perm.UPDATE_PACKAGE,
        Perm.DELETE_PACKAGE,

        # Cart
        # Required for booking tests on behalf of walk-in/customers
        Perm.MANAGE_OWN_CART,

        # Orders
        Perm.VIEW_ALL_ORDERS,
        Perm.UPDATE_ORDER,
        Perm.CANCEL_ANY_ORDER,
        Perm.UPDATE_PAYMENT,
        Perm.CHECKOUT,
        Perm.VIEW_OWN_ORDERS,
        Perm.CANCEL_OWN_ORDER,

        # Reports
        Perm.VIEW_ALL_REPORTS,
        Perm.UPLOAD_REPORT,

        # Coupons
        Perm.VIEW_ALL_COUPONS,
        Perm.CREATE_COUPON,
        Perm.UPDATE_COUPON,
        Perm.DELETE_COUPON,
        Perm.TOGGLE_COUPON,

        # Users
        Perm.VIEW_ALL_USERS,
        Perm.UPDATE_ANY_USER,
        Perm.DISABLE_USER,

        # Profile
        Perm.VIEW_OWN_PROFILE,
        Perm.UPDATE_OWN_PROFILE,
        Perm.DELETE_OWN_PROFILE,

        
    },

    UserRoles.patient.value: {

        # Browse catalogue
        Perm.VIEW_TEST,
        Perm.VIEW_CATEGORY,
        Perm.VIEW_PACKAGE,

        # Cart
        Perm.MANAGE_OWN_CART,

        # Orders
        Perm.CHECKOUT,
        Perm.VIEW_OWN_ORDERS,
        Perm.CANCEL_OWN_ORDER,
        Perm.UPDATE_PAYMENT,

        # Reports
        Perm.VIEW_OWN_REPORTS,
        
        # Coupons
        Perm.VIEW_ACTIVE_COUPONS,
        Perm.VALIDATE_COUPON,
        Perm.APPLY_COUPON,
        Perm.VIEW_OWN_COUPON_HIST,

        # Profile
        Perm.VIEW_OWN_PROFILE,
        Perm.UPDATE_OWN_PROFILE,
        Perm.DELETE_OWN_PROFILE,
    },
}


# ─────────────────────────────────────────────────────────────────────────────
#  HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def get_permissions(role: str) -> set[str]:
    """Return the full permission set for a role. Empty set for unknown roles."""
    return ROLE_PERMISSIONS.get(role, set())


def has_permission(role: str, permission: str) -> bool:
    """
    True if role holds the given permission.
    Superadmin with MANAGE_ALL wildcard always returns True.
    """
    perms = get_permissions(role)
    return Perm.MANAGE_ALL in perms or permission in perms


def has_all_permissions(role: str, *permissions: str) -> bool:
    """True only if role has EVERY listed permission."""
    return all(has_permission(role, p) for p in permissions)


def has_any_permission(role: str, *permissions: str) -> bool:
    """True if role has AT LEAST ONE of the listed permissions."""
    return any(has_permission(role, p) for p in permissions)


def list_missing_permissions(role: str, *permissions: str) -> list[str]:
    """Return which permissions are missing for a role (for error messages)."""
    return [p for p in permissions if not has_permission(role, p)]