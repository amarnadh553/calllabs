from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import List, Optional, Generic, TypeVar
from calllabs.models.schemas.tests import TestResponse

T = TypeVar("T")

class CategoryBase(BaseModel):
    category_name: str
    category_code: Optional[str] = None
    category_type: Optional[str] = None
    category_alias: Optional[str] = None
    category_description: Optional[str] = None
    category_instructions: Optional[str] = None
    category_discount: Optional[float] = 0.0
    category_striked_price: float
    final_price: float
    sample_type: Optional[str] = None
    report_time: Optional[str] = None
    fasting_required: Optional[bool] = False
    is_active: Optional[bool] = True
    child_tests: Optional[List[str]] = []

    model_config = ConfigDict(from_attributes=True)


class CategoriesCreate(CategoryBase):
    pass


class CategoriesUpdate(BaseModel):
    category_name: Optional[str] = None
    category_code: Optional[str] = None
    category_type: Optional[str] = None
    category_alias: Optional[str] = None
    category_description: Optional[str] = None
    category_instructions: Optional[str] = None
    category_discount: Optional[float] = None
    category_striked_price: Optional[float] = None
    final_price: Optional[float] = None
    sample_type: Optional[str] = None
    report_time: Optional[str] = None
    fasting_required: Optional[bool] = None
    is_active: Optional[bool] = None
    child_tests: Optional[List[str]] = None

    model_config = ConfigDict(from_attributes=True)


class CategoriesResponse(CategoryBase):
    category_uid: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str]
    updated_by: Optional[str]
    child_tests: Optional[List[TestResponse]] = []
    addition_of_all_striked_prices: Optional[int] = 0
    addition_of_all_final_price: Optional[int] = 0


class PaginatedResponse(Generic[T]):
    total: int
    page: int
    limit: int
    data: List[T]

    model_config = ConfigDict(from_attributes=True)

class CategoriesPaginatedResponse(BaseModel):
    total: int
    page: int
    limit: int
    data: List[CategoriesResponse]

class CategoriesUpdate(BaseModel):
    category_name: Optional[str] = None
    category_code: Optional[str] = None
    category_type: Optional[str] = None
    category_alias: Optional[str] = None
    category_description: Optional[str] = None
    category_instructions: Optional[str] = None
    category_discount: Optional[float] = None
    category_striked_price: Optional[float] = None
    final_price: Optional[float] = None
    sample_type: Optional[str] = None
    report_time: Optional[str] = None
    fasting_required: Optional[bool] = None
    is_active: Optional[bool] = None
    child_tests: Optional[List[str]] = None

    model_config = ConfigDict(from_attributes=True)
