from pydantic import BaseModel
from typing import List, Optional

class CartData(BaseModel):
    test_codes: Optional[List[str]] = []
    category_codes: Optional[List[str]] = []
    package_codes: Optional[List[str]] = []

class AddToCartRequest(BaseModel):
    data: CartData

class CartResponse(BaseModel):
    message: str
    username: str
    data: CartData
