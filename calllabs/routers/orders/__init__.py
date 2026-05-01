from sqlalchemy.orm import Session
from calllabs.utils.database import get_db
from fastapi import APIRouter, Depends, Query
from calllabs.auth import get_current_active_user
from calllabs.auth.db_models import UserAuth
from calllabs.services.orders import OrderService
from calllabs.models.schemas.orders import (
    CheckoutRequest,
    UpdateOrderStatusRequest,
    UpdatePaymentRequest,
)
from calllabs.auth.role_dependencies import ADMIN_PRIVILEGED


router = APIRouter(prefix="/orders", tags=["Orders"])


# ── User endpoints ─────────────────────────────────────────────────────────────

@router.post("/checkout")
async def checkout(
    payload: CheckoutRequest,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """
    Convert the current cart into a confirmed order.
    Validates cart, resolves prices server-side, snapshots items, clears cart.
    """
    service = OrderService(db)
    return await service.checkout(current_user.username, payload)


@router.get("/my_orders")
async def get_my_orders(
    page:  int = Query(1,  ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """List all orders placed by the logged-in user (paginated)."""
    service = OrderService(db)
    return await service.get_my_orders(current_user.username, page, limit)


@router.get("/my_orders/{order_number}")
async def get_order_detail(
    order_number: str,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """Full detail of one order, including all items (user-scoped)."""
    service = OrderService(db)
    return await service.get_order_detail(current_user.username, order_number)


@router.post("/my_orders/{order_number}/cancel")
async def cancel_order(
    order_number: str,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """Cancel an order that is still in 'pending' or 'confirmed' status."""
    service = OrderService(db)
    return await service.cancel_order(current_user.username, order_number)


@router.patch("/my_orders/{order_number}/payment")
async def update_payment(
    order_number: str,
    payload: UpdatePaymentRequest,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """
    Record the payment gateway result for an order.
    Call this from your payment gateway webhook / callback handler.
    """
    service = OrderService(db)
    return await service.update_payment(current_user.username, order_number, payload)


# ── Admin endpoints ────────────────────────────────────────────────────────────

@router.get("/all_orders", dependencies=ADMIN_PRIVILEGED)
async def get_all_orders(
    page:  int = Query(1,  ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """Admin: list all orders across all users (paginated)."""
    service = OrderService(db)
    return await service.get_all_orders(page, limit)


@router.get("/all_orders/{order_number}", dependencies=ADMIN_PRIVILEGED)
async def get_order_detail_admin(
    order_number: str,
    db: Session = Depends(get_db),
):
    """Admin: full order detail including user info and all items."""
    service = OrderService(db)
    return await service.get_order_detail_admin(order_number)


@router.patch("/all_orders/{order_number}/status", dependencies=ADMIN_PRIVILEGED)
async def update_order_status(
    order_number: str,
    payload: UpdateOrderStatusRequest,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """Admin: advance an order through its lifecycle status machine."""
    service = OrderService(db)
    return await service.update_order_status(order_number, payload, current_user.username)