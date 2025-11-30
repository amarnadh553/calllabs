# calllabs/routers/cart_router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from calllabs.utils.database import get_db
from calllabs.models.schemas.cart import AddToCartRequest
from calllabs.auth import get_current_active_user
from calllabs.services.cart import CartService
from calllabs.auth.db_models import UserAuth



router = APIRouter(prefix="/cart", tags=["Cart"])

@router.post("/add")
async def add_to_cart(
    payload: AddToCartRequest,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user)
):
    service = CartService(db)
    return await service.add_to_cart(current_user.username, payload.data.dict())


@router.put("/update")
async def update_cart(
    payload: AddToCartRequest,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user)
):
    service = CartService(db)
    return await service.update_cart(current_user.username, payload.data.dict())


@router.get("/get_cart")
async def get_cart(
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user)
):
    service = CartService(db)
    return await service.get_cart(current_user.username)

@router.delete("/remove_item")
async def remove_item(
    code: str,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user)
):
    service = CartService(db)
    return await service.delete_specific_item(current_user.username, code)
