from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import List, Optional, Generic, TypeVar
from calllabs.models.schemas.tests import TestResponse

T = TypeVar("T")

class PackageBase(BaseModel):
    package_name: str
    package_code: Optional[str] = None
    package_type: Optional[str] = None
    package_alias: Optional[str] = None
    package_description: Optional[str] = None
    package_instructions: Optional[str] = None
    package_discount: Optional[float] = 0.0
    package_striked_price: float
    final_price: float
    sample_type: Optional[str] = None
    report_time: Optional[str] = None
    fasting_required: Optional[bool] = False
    is_active: Optional[bool] = True
    child_tests: Optional[List[str]] = []

    model_config = ConfigDict(from_attributes=True)


class PackageCreate(PackageBase):
    pass


class PackageUpdate(BaseModel):
    package_name: Optional[str] = None
    package_code: Optional[str] = None
    package_type: Optional[str] = None
    package_alias: Optional[str] = None
    package_description: Optional[str] = None
    package_instructions: Optional[str] = None
    package_discount: Optional[float] = None
    package_striked_price: Optional[float] = None
    final_price: Optional[float] = None
    sample_type: Optional[str] = None
    report_time: Optional[str] = None
    fasting_required: Optional[bool] = None
    is_active: Optional[bool] = None
    child_tests: Optional[List[str]] = None

    model_config = ConfigDict(from_attributes=True)


class PackageResponse(PackageBase):
    package_uid: int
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

class PackagePaginatedResponse(BaseModel):
    total: int
    page: int
    limit: int
    data: List[PackageResponse]

class PackageUpdate(BaseModel):
    package_name: Optional[str] = None
    package_code: Optional[str] = None
    package_type: Optional[str] = None
    package_alias: Optional[str] = None
    package_description: Optional[str] = None
    package_instructions: Optional[str] = None
    package_discount: Optional[float] = None
    package_striked_price: Optional[float] = None
    final_price: Optional[float] = None
    sample_type: Optional[str] = None
    report_time: Optional[str] = None
    fasting_required: Optional[bool] = None
    is_active: Optional[bool] = None
    child_tests: Optional[List[str]] = None

    model_config = ConfigDict(from_attributes=True)
