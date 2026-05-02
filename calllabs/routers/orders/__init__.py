# Third-party libraries
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, Query

# internal imports
from calllabs.utils.database import get_db
from calllabs.auth import get_current_active_user
from calllabs.auth.db_models import UserAuth
from calllabs.services.orders import OrderService
from calllabs.models.schemas.orders import (CheckoutRequest,
                                            UpdateOrderStatusRequest,
                                            UpdatePaymentRequest,
                                            )
from calllabs.auth.dependencies import (ORDERS_CHECKOUT,
                                        ORDERS_OWN,
                                        ORDERS_CANCEL_OWN,
                                        ORDERS_PAYMENT,
                                        ORDERS_ALL,
                                        ORDERS_UPDATE,
                                        )

router = APIRouter(prefix="/orders", tags=["Orders"])


# User endpoints
@router.post("/checkout", dependencies=ORDERS_CHECKOUT)
async def checkout(payload: CheckoutRequest, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user), ):
    service = OrderService(db)
    return await service.checkout(current_user.username, payload)

@router.get("/my_orders", dependencies=ORDERS_OWN)
async def get_my_orders(page:  int = Query(1,  ge=1), limit: int = Query(10, ge=1), db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user), ):
    service = OrderService(db)
    return await service.get_my_orders(current_user.username, page, limit)

@router.get("/my_orders/{order_number}", dependencies=ORDERS_OWN)
async def get_order_detail(order_number: str, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user), ):
    service = OrderService(db)
    return await service.get_order_detail(current_user.username, order_number)

@router.post("/my_orders/{order_number}/cancel", dependencies=ORDERS_CANCEL_OWN)
async def cancel_order(order_number: str, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user), ):
    service = OrderService(db)
    return await service.cancel_order(current_user.username, order_number)

@router.patch("/my_orders/{order_number}/payment", dependencies=ORDERS_PAYMENT)
async def update_payment(order_number: str, payload: UpdatePaymentRequest, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user), ):
    service = OrderService(db)
    return await service.update_payment(current_user.username, order_number, payload)


# Admin endpoints
@router.get("/all_orders", dependencies=ORDERS_ALL)
async def get_all_orders(page:  int = Query(1,  ge=1), limit: int = Query(10, ge=1), db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user),):
    service = OrderService(db)
    return await service.get_all_orders(page, limit)

@router.get("/all_orders/{order_number}", dependencies=ORDERS_ALL)
async def get_order_detail_admin(order_number: str, db: Session = Depends(get_db), ):
    service = OrderService(db)
    return await service.get_order_detail_admin(order_number)

@router.patch("/all_orders/{order_number}/status", dependencies=ORDERS_UPDATE)
async def update_order_status(order_number: str, payload: UpdateOrderStatusRequest, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user), ):
    service = OrderService(db)
    return await service.update_order_status(order_number, payload, current_user.username)