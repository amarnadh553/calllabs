# Third-party libraries
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException

# internal imports
from calllabs.utils.database import get_db
from calllabs.auth.db_models import UserAuth
from calllabs.services.cart import CartService
from calllabs.auth import get_current_active_user
from calllabs.models.schemas.cart import AddToCartRequest

from calllabs.auth.dependencies import CART_OWN

router = APIRouter(prefix="/cart", tags=["Cart"])

@router.post("/add", dependencies=CART_OWN)
async def add_to_cart(payload: AddToCartRequest, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = CartService(db)
    return await service.add_to_cart(current_user.username, payload.data.dict())

@router.put("/update", dependencies=CART_OWN)
async def update_cart(payload: AddToCartRequest, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = CartService(db)
    return await service.update_cart(current_user.username, payload.data.dict())

@router.get("/get_cart", dependencies=CART_OWN)
async def get_cart(db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = CartService(db)
    return await service.get_cart(current_user.username)

@router.delete("/remove_item", dependencies=CART_OWN)
async def remove_item(code: str, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = CartService(db)
    return await service.delete_specific_item(current_user.username, code)
