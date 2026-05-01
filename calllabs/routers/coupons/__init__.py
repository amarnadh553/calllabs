from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from calllabs.auth import get_current_active_user
from calllabs.auth.db_models import UserAuth
from calllabs.auth.role_dependencies import ADMIN_PRIVILEGED, ADMIN_PATIENT_PRIVILEGED
from calllabs.models.schemas.coupons import (
    CouponCreate,
    CouponUpdate,
    CouponValidateRequest,
    CouponApplyRequest,
)
from calllabs.services.coupons import CouponService
from calllabs.utils.database import get_db


router = APIRouter(prefix="/coupons", tags=["Coupons"])


# ════════════════════════════════════════════════════════
# ADMIN ENDPOINTS
# ════════════════════════════════════════════════════════

@router.post("/create_coupon", dependencies=ADMIN_PRIVILEGED)
async def create_coupon(
    request: CouponCreate,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """Admin: create a new discount coupon."""
    service = CouponService(db)
    return await service.create_coupon(request, created_by=current_user.username)


@router.get("/get_all_coupons", dependencies=ADMIN_PRIVILEGED)
async def get_all_coupons(
    page:  int = Query(1,  ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
):
    """Admin: paginated list of all coupons (active + inactive)."""
    service = CouponService(db)
    return await service.get_all_coupons(page=page, limit=limit)


@router.get("/coupon/{coupon_code}", dependencies=ADMIN_PRIVILEGED)
async def get_coupon_by_code(
    coupon_code: str,
    db: Session = Depends(get_db),
):
    """Admin: get full coupon detail by code."""
    service = CouponService(db)
    return await service.get_coupon_by_code(coupon_code)


@router.put("/coupon/{coupon_code}", dependencies=ADMIN_PRIVILEGED)
async def update_coupon_by_code(
    coupon_code: str,
    request: CouponUpdate,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """Admin: partially update a coupon (COALESCE — only sent fields are updated)."""
    service = CouponService(db)
    return await service.update_coupon_by_code(
        coupon_code, request, updated_by=current_user.username
    )


@router.delete("/coupon/{coupon_code}", dependencies=ADMIN_PRIVILEGED)
async def delete_coupon_by_code(
    coupon_code: str,
    db: Session = Depends(get_db),
):
    """Admin: permanently delete a coupon."""
    service = CouponService(db)
    return await service.delete_coupon_by_code(coupon_code)


@router.patch("/coupon/{coupon_code}/toggle", dependencies=ADMIN_PRIVILEGED)
async def toggle_coupon_status(
    coupon_code: str,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """Admin: flip a coupon between active and inactive without deleting it."""
    service = CouponService(db)
    return await service.toggle_coupon_status(
        coupon_code, updated_by=current_user.username
    )


# ════════════════════════════════════════════════════════
# USER ENDPOINTS
# ════════════════════════════════════════════════════════

@router.get("/get_active_coupons", dependencies=ADMIN_PATIENT_PRIVILEGED)
async def get_active_coupons(
    page:  int = Query(1,  ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
):
    """
    User: browse all currently valid coupons.
    Shows only public fields (no internal counters).
    """
    service = CouponService(db)
    return await service.get_active_coupons(page=page, limit=limit)


@router.post("/validate_coupon")
async def validate_coupon(
    request: CouponValidateRequest,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """
    User: validate a coupon code before placing an order.
    Returns the exact discount amount and final order total.
    Call this when the user clicks 'Apply' on the checkout page.
    """
    service = CouponService(db)
    return await service.validate_coupon(request, username=current_user.username)


@router.post("/apply_coupon")
async def apply_coupon(
    request: CouponApplyRequest,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """
    Internal: record coupon usage after an order is successfully created.
    Called by OrderService internally — but also exposed here for direct use.
    """
    service = CouponService(db)
    return await service.apply_coupon(request, username=current_user.username)


@router.get("/my_coupon_history")
async def get_my_coupon_history(
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """User: view all coupons they have used with order references."""
    service = CouponService(db)
    return await service.get_my_coupon_history(username=current_user.username)