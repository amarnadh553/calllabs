from pydantic import BaseModel, ConfigDict
from datetime import datetime
from pydantic.generics import GenericModel
from typing import Generic, TypeVar, List, Optional

T = TypeVar("T")

# --------------------------
# Base Schema
# --------------------------
class TestBase(BaseModel):
    test_name: str
    test_code: Optional[str] = None
    test_type: Optional[str] = None
    test_alias: Optional[str] = None
    test_category: Optional[str] = None
    test_description: Optional[str] = None
    test_instructions: Optional[str] = None
    test_discount: Optional[float] = 0.0
    test_striked_price: float
    final_price: float
    sample_type: Optional[str] = None
    report_time: Optional[str] = None
    fasting_required: Optional[bool] = False
    gender_applicability: Optional[str] = None
    age_restriction: Optional[str] = None
    is_active: Optional[bool] = True

    model_config = ConfigDict(from_attributes=True)

# --------------------------
# Create & Update Schemas
# --------------------------
class TestCreate(TestBase):
    pass

class TestUpdate(BaseModel):
    test_name: Optional[str] = None
    test_code: Optional[str] = None
    test_type: Optional[str] = None
    test_alias: Optional[str] = None
    test_category: Optional[str] = None
    test_description: Optional[str] = None
    test_instructions: Optional[str] = None
    test_discount: Optional[float] = None
    test_striked_price: Optional[float] = None
    final_price: Optional[float] = None
    sample_type: Optional[str] = None
    report_time: Optional[str] = None
    fasting_required: Optional[bool] = None
    gender_applicability: Optional[str] = None
    age_restriction: Optional[str] = None
    is_active: Optional[bool] = None

    model_config = ConfigDict(from_attributes=True)

# --------------------------
# Response Schema
# --------------------------
class TestResponse(BaseModel):
    test_uid: int
    test_name: str
    test_code: Optional[str]
    test_type: Optional[str]
    test_alias: Optional[str]
    test_category: Optional[str]
    test_description: Optional[str]
    test_instructions: Optional[str]
    test_discount: Optional[float]
    test_striked_price: float
    final_price: float
    sample_type: Optional[str]
    report_time: Optional[str]
    fasting_required: Optional[bool]
    gender_applicability: Optional[str]
    age_restriction: Optional[str]
    is_active: Optional[bool]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --------------------------
# Pagination Schema
# --------------------------
class PaginatedResponse(GenericModel, Generic[T]):
    total: int
    page: int
    limit: int
    data: List[T]

    model_config = ConfigDict(from_attributes=True)
