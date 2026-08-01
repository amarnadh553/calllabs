"""
calllabs/auth/dependencies.py
==============================
Ready-made FastAPI dependency guards for every route in the system.

Usage in routers:
    from calllabs.auth.dependencies import TESTS_READ, TESTS_WRITE

    @router.get("/get_all_tests", dependencies=TESTS_READ)
    async def get_tests(...): ...

When AUTH_ENABLED=false  → all guards are no-ops (RoleChecker.no-op)
When RBAC_ENABLED=false  → token validated but roles/permissions skipped
When both true           → full enforcement

═══════════════════════════════════════════════════════════════════════════════
COMPLETE ROLE / PERMISSION MAP  (all 42 API endpoints)
═══════════════════════════════════════════════════════════════════════════════

  PUBLIC (no auth):
    GET  /heartbeat
    POST /authenticate/signup
    POST /authenticate/send-otp
    POST /authenticate/login
    POST /authenticate/token
    POST /authenticate/refresh

  TESTS:
    POST /tests/create_test              → superadmin, admin      | CREATE_TEST
    GET  /tests/get_all_tests            → superadmin, admin, patient | VIEW_TEST
    GET  /tests/test/{code}              → superadmin, admin, patient | VIEW_TEST
    PUT  /tests/test/{code}              → superadmin, admin      | UPDATE_TEST
    DELETE /tests/test/{code}            → superadmin, admin      | DELETE_TEST

  CATEGORIES:
    POST /categories/create_category     → superadmin, admin      | CREATE_CATEGORY
    GET  /categories/get_all_categories  → superadmin, admin, patient | VIEW_CATEGORY
    GET  /categories/category/{code}     → superadmin, admin, patient | VIEW_CATEGORY
    PUT  /categories/category/{code}     → superadmin, admin      | UPDATE_CATEGORY
    DELETE /categories/category/{code}   → superadmin, admin      | DELETE_CATEGORY

  PACKAGES:
    POST /packages/create_package        → superadmin, admin      | CREATE_PACKAGE
    GET  /packages/get_all_packages      → superadmin, admin, patient | VIEW_PACKAGE
    GET  /packages/package/{code}        → superadmin, admin, patient | VIEW_PACKAGE
    PUT  /packages/package/{code}        → superadmin, admin      | UPDATE_PACKAGE
    DELETE /packages/package/{code}      → superadmin, admin      | DELETE_PACKAGE

  CART:
    POST /cart/add                       → superadmin, admin, patient | MANAGE_OWN_CART
    PUT  /cart/update                    → superadmin, admin, patient | MANAGE_OWN_CART
    GET  /cart/get_cart                  → superadmin, admin, patient | MANAGE_OWN_CART
    DELETE /cart/remove_item             → superadmin, admin, patient | MANAGE_OWN_CART

  ORDERS:
    POST /orders/checkout                → superadmin, admin, patient | CHECKOUT
    GET  /orders/my_orders               → superadmin, admin, patient | VIEW_OWN_ORDERS
    GET  /orders/my_orders/{number}      → superadmin, admin, patient | VIEW_OWN_ORDERS
    POST /orders/my_orders/{number}/cancel → superadmin, admin, patient | CANCEL_OWN_ORDER
    PATCH /orders/my_orders/{number}/payment → superadmin, admin, patient | UPDATE_PAYMENT
    GET  /orders/all_orders              → superadmin, admin      | VIEW_ALL_ORDERS
    GET  /orders/all_orders/{number}     → superadmin, admin      | VIEW_ALL_ORDERS
    PATCH /orders/all_orders/{number}/status → superadmin, admin  | UPDATE_ORDER

  REPORTS:
    GET /reports/overview                → superadmin, admin      | VIEW_ALL_REPORTS
    GET /reports/daily_trend             → superadmin, admin      | VIEW_ALL_REPORTS
    GET /reports/monthly_trend           → superadmin, admin      | VIEW_ALL_REPORTS
    GET /reports/top_items               → superadmin, admin      | VIEW_ALL_REPORTS
    GET /reports/collection_type_breakdown → superadmin, admin    | VIEW_ALL_REPORTS
    GET /reports/payment_method_breakdown  → superadmin, admin    | VIEW_ALL_REPORTS
    GET /reports/status_distribution     → superadmin, admin      | VIEW_ALL_REPORTS
    GET /reports/slot_popularity         → superadmin, admin      | VIEW_ALL_REPORTS
    GET /reports/recent_orders           → superadmin, admin      | VIEW_ALL_REPORTS
    GET /reports/my_summary              → superadmin, admin, patient | VIEW_OWN_REPORTS
    GET /reports/my_top_tests            → superadmin, admin, patient | VIEW_OWN_REPORTS

  COUPONS:
    POST /coupons/create_coupon          → superadmin, admin      | CREATE_COUPON
    GET  /coupons/get_all_coupons        → superadmin, admin      | VIEW_ALL_COUPONS
    GET  /coupons/coupon/{code}          → superadmin, admin      | VIEW_ALL_COUPONS
    PUT  /coupons/coupon/{code}          → superadmin, admin      | UPDATE_COUPON
    DELETE /coupons/coupon/{code}        → superadmin, admin      | DELETE_COUPON
    PATCH /coupons/coupon/{code}/toggle  → superadmin, admin      | TOGGLE_COUPON
    GET  /coupons/get_active_coupons     → superadmin, admin, patient | VIEW_ACTIVE_COUPONS
    POST /coupons/validate_coupon        → superadmin, admin, patient | VALIDATE_COUPON
    POST /coupons/apply_coupon           → superadmin, admin, patient | APPLY_COUPON
    GET  /coupons/my_coupon_history      → superadmin, admin, patient | VIEW_OWN_COUPON_HIST
"""

from fastapi import Depends

from calllabs.auth.checker import RoleChecker
from calllabs.auth.models import UserRoles
from calllabs.auth.permissions import Perm

# ── Role shorthand ─────────────────────────────────────────────────────────────
_SA  = UserRoles.superadmin.value
_ADM = UserRoles.admin.value
_PAT = UserRoles.patient.value
_ALL = [_SA, _ADM, _PAT]        # any authenticated user
_STAFF = [_SA, _ADM]             # admin and above only


# ══════════════════════════════════════════════════════════════════════════════
#  TESTS
# ══════════════════════════════════════════════════════════════════════════════

TESTS_READ   = [Depends(RoleChecker(allowed_roles=_ALL,   require_permissions=[Perm.VIEW_TEST]))]
TESTS_WRITE  = [Depends(RoleChecker(allowed_roles=_STAFF, require_permissions=[Perm.CREATE_TEST, Perm.UPDATE_TEST], match="ANY"))]
TESTS_CREATE = [Depends(RoleChecker(allowed_roles=_STAFF, require_permissions=[Perm.CREATE_TEST]))]
TESTS_UPDATE = [Depends(RoleChecker(allowed_roles=_STAFF, require_permissions=[Perm.UPDATE_TEST]))]
TESTS_DELETE = [Depends(RoleChecker(allowed_roles=_STAFF, require_permissions=[Perm.DELETE_TEST]))]


# ══════════════════════════════════════════════════════════════════════════════
#  CATEGORIES
# ══════════════════════════════════════════════════════════════════════════════

CATEGORIES_READ   = [Depends(RoleChecker(allowed_roles=_ALL,   require_permissions=[Perm.VIEW_CATEGORY]))]
CATEGORIES_CREATE = [Depends(RoleChecker(allowed_roles=_STAFF, require_permissions=[Perm.CREATE_CATEGORY]))]
CATEGORIES_UPDATE = [Depends(RoleChecker(allowed_roles=_STAFF, require_permissions=[Perm.UPDATE_CATEGORY]))]
CATEGORIES_DELETE = [Depends(RoleChecker(allowed_roles=_STAFF, require_permissions=[Perm.DELETE_CATEGORY]))]

# Backwards compat alias
CATEGORIES_WRITE = CATEGORIES_CREATE


# ══════════════════════════════════════════════════════════════════════════════
#  PACKAGES
# ══════════════════════════════════════════════════════════════════════════════

PACKAGES_READ   = [Depends(RoleChecker(allowed_roles=_ALL,   require_permissions=[Perm.VIEW_PACKAGE]))]
PACKAGES_CREATE = [Depends(RoleChecker(allowed_roles=_STAFF, require_permissions=[Perm.CREATE_PACKAGE]))]
PACKAGES_UPDATE = [Depends(RoleChecker(allowed_roles=_STAFF, require_permissions=[Perm.UPDATE_PACKAGE]))]
PACKAGES_DELETE = [Depends(RoleChecker(allowed_roles=_STAFF, require_permissions=[Perm.DELETE_PACKAGE]))]

PACKAGES_WRITE = PACKAGES_CREATE


# ══════════════════════════════════════════════════════════════════════════════
#  CART  (patient-owned operations)
# ══════════════════════════════════════════════════════════════════════════════

CART_OWN = [Depends(RoleChecker(allowed_roles=_ALL, require_permissions=[Perm.MANAGE_OWN_CART]))]

# Backwards compat
CART_MANAGE = CART_OWN


# ══════════════════════════════════════════════════════════════════════════════
#  ORDERS
# ══════════════════════════════════════════════════════════════════════════════

ORDERS_CHECKOUT = [Depends(RoleChecker(allowed_roles=_ALL, require_permissions=[Perm.CHECKOUT]))]
ORDERS_OWN = [Depends(RoleChecker(allowed_roles=_ALL, require_permissions=[Perm.VIEW_OWN_ORDERS]))]
ORDERS_CANCEL_OWN = [Depends(RoleChecker(allowed_roles=_ALL, require_permissions=[Perm.CANCEL_OWN_ORDER]))]

ORDERS_PAYMENT = [
    Depends(RoleChecker(
        allowed_roles=_ALL,
        require_permissions=[Perm.UPDATE_PAYMENT],
    ))
]

ORDERS_ALL = [
    Depends(RoleChecker(
        allowed_roles=_STAFF,
        require_permissions=[Perm.VIEW_ALL_ORDERS],
    ))
]

ORDERS_UPDATE = [
    Depends(RoleChecker(
        allowed_roles=_STAFF,
        require_permissions=[Perm.UPDATE_ORDER],
    ))
]

ORDERS_CANCEL_ANY = [
    Depends(RoleChecker(
        allowed_roles=_STAFF,
        require_permissions=[Perm.CANCEL_ANY_ORDER],
    ))
]


# ══════════════════════════════════════════════════════════════════════════════
#  REPORTS
# ══════════════════════════════════════════════════════════════════════════════

REPORTS_ALL = [
    Depends(RoleChecker(
        allowed_roles=_STAFF,
        require_permissions=[Perm.VIEW_ALL_REPORTS],
    ))
]

REPORTS_OWN = [
    Depends(RoleChecker(
        allowed_roles=_ALL,
        require_permissions=[Perm.VIEW_OWN_REPORTS],
    ))
]

REPORTS_UPLOAD = [
    Depends(RoleChecker(
        allowed_roles=_STAFF,
        require_permissions=[Perm.UPLOAD_REPORT],
    ))
]


# ══════════════════════════════════════════════════════════════════════════════
#  COUPONS
# ══════════════════════════════════════════════════════════════════════════════

# Admin
COUPONS_ALL = [
    Depends(RoleChecker(
        allowed_roles=_STAFF,
        require_permissions=[Perm.VIEW_ALL_COUPONS],
    ))
]

COUPONS_CREATE = [
    Depends(RoleChecker(
        allowed_roles=_STAFF,
        require_permissions=[Perm.CREATE_COUPON],
    ))
]

COUPONS_UPDATE = [
    Depends(RoleChecker(
        allowed_roles=_STAFF,
        require_permissions=[Perm.UPDATE_COUPON],
    ))
]

COUPONS_DELETE = [
    Depends(RoleChecker(
        allowed_roles=_STAFF,
        require_permissions=[Perm.DELETE_COUPON],
    ))
]

COUPONS_TOGGLE = [
    Depends(RoleChecker(
        allowed_roles=_STAFF,
        require_permissions=[Perm.TOGGLE_COUPON],
    ))
]

# Patient
COUPONS_BROWSE = [
    Depends(RoleChecker(
        allowed_roles=_ALL,
        require_permissions=[Perm.VIEW_ACTIVE_COUPONS],
    ))
]

COUPONS_VALIDATE = [
    Depends(RoleChecker(
        allowed_roles=_ALL,
        require_permissions=[Perm.VALIDATE_COUPON],
    ))
]

COUPONS_APPLY = [
    Depends(RoleChecker(
        allowed_roles=_ALL,
        require_permissions=[Perm.APPLY_COUPON],
    ))
]

COUPONS_HISTORY = [
    Depends(RoleChecker(
        allowed_roles=_ALL,
        require_permissions=[Perm.VIEW_OWN_COUPON_HIST],
    ))
]


# ══════════════════════════════════════════════════════════════════════════════
#  USERS / ADMIN MANAGEMENT
# ══════════════════════════════════════════════════════════════════════════════

USERS_PROFILE_READ   = [Depends(RoleChecker(allowed_roles=_ALL, require_permissions=[Perm.VIEW_OWN_PROFILE]))]
USERS_PROFILE_UPDATE = [Depends(RoleChecker(allowed_roles=_ALL, require_permissions=[Perm.UPDATE_OWN_PROFILE]))]
USERS_PROFILE_DELETE = [Depends(RoleChecker(allowed_roles=_ALL, require_permissions=[Perm.DELETE_OWN_PROFILE]))]
SUPERADMIN_ONLY      = [Depends(RoleChecker(allowed_roles=[_SA], deny_message="This action is restricted to superadmins only."))]


# ═══════════════════════════════════════════════════════════════════════
# USERS - Admin
# ═══════════════════════════════════════════════════════════════════════

USERS_READ = [Depends(RoleChecker(allowed_roles=_STAFF, require_permissions=[Perm.VIEW_ALL_USERS]))]
USERS_CREATE = [Depends(RoleChecker(allowed_roles=_STAFF, require_permissions=[Perm.CREATE_USER]))]
USERS_UPDATE = [Depends(RoleChecker(allowed_roles=_STAFF, require_permissions=[Perm.UPDATE_ANY_USER]))]
USERS_DISABLE = [Depends(RoleChecker(allowed_roles=[_SA], require_permissions=[Perm.DISABLE_USER]))]
USERS_ENABLE = [Depends(RoleChecker(allowed_roles=[_SA], require_permissions=[Perm.ENABLE_USER]))]
USERS_DELETE = [Depends(RoleChecker(allowed_roles=[_SA], require_permissions=[Perm.DELETE_USER]))]

# ══════════════════════════════════════════════════════════════════════════════
#  LEGACY ALIASES  (keep old imports from breaking)
# ══════════════════════════════════════════════════════════════════════════════

ADMIN_PRIVILEGED         = TESTS_WRITE          # admin + superadmin write
PATIENT_PRIVILEGED       = TESTS_READ           # all roles read
ADMIN_PATIENT_PRIVILEGED = TESTS_READ           # all roles read