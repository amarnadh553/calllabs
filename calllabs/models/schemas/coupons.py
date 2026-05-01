from pydantic import BaseModel, ConfigDict, field_validator
from datetime import datetime
from typing import List, Optional


# ── Base ──────────────────────────────────────────────────────────────────────

class CouponBase(BaseModel):
    coupon_code:         str
    coupon_title:        str
    coupon_description:  Optional[str]  = None
    discount_type:       str            = "percentage"   # 'percentage' | 'flat'
    discount_value:      float
    min_order_amount:    float          = 0.0
    max_discount_amount: Optional[float] = None
    max_uses:            Optional[int]  = None
    max_uses_per_user:   int            = 1
    valid_from:          Optional[datetime] = None
    valid_until:         Optional[datetime] = None
    is_active:           Optional[bool] = True
    applicable_to:       str            = "all"          # 'all' | 'test' | 'category' | 'package'

    @field_validator("discount_type")
    @classmethod
    def validate_discount_type(cls, v):
        if v not in ("percentage", "flat"):
            raise ValueError("discount_type must be 'percentage' or 'flat'")
        return v

    @field_validator("applicable_to")
    @classmethod
    def validate_applicable_to(cls, v):
        if v not in ("all", "test", "category", "package"):
            raise ValueError("applicable_to must be 'all', 'test', 'category', or 'package'")
        return v

    @field_validator("discount_value")
    @classmethod
    def validate_discount_value(cls, v):
        if v <= 0:
            raise ValueError("discount_value must be greater than 0")
        return v

    model_config = ConfigDict(from_attributes=True)


# ── Create ────────────────────────────────────────────────────────────────────

class CouponCreate(CouponBase):
    pass


# ── Update ────────────────────────────────────────────────────────────────────

class CouponUpdate(BaseModel):
    coupon_title:        Optional[str]   = None
    coupon_description:  Optional[str]   = None
    discount_type:       Optional[str]   = None
    discount_value:      Optional[float] = None
    min_order_amount:    Optional[float] = None
    max_discount_amount: Optional[float] = None
    max_uses:            Optional[int]   = None
    max_uses_per_user:   Optional[int]   = None
    valid_from:          Optional[datetime] = None
    valid_until:         Optional[datetime] = None
    is_active:           Optional[bool]  = None
    applicable_to:       Optional[str]   = None

    model_config = ConfigDict(from_attributes=True)


# ── Admin response (full detail) ──────────────────────────────────────────────

class CouponResponse(CouponBase):
    coupon_uid:          int
    used_count:          int
    created_at:          datetime
    updated_at:          datetime
    created_by:          Optional[str]
    updated_by:          Optional[str]


# ── Paginated (admin list) ────────────────────────────────────────────────────

class CouponPaginatedResponse(BaseModel):
    total: int
    page:  int
    limit: int
    data:  List[CouponResponse]

    model_config = ConfigDict(from_attributes=True)


# ── Public coupon (user-facing — hides internal fields) ───────────────────────

class CouponPublicResponse(BaseModel):
    coupon_code:         str
    coupon_title:        str
    coupon_description:  Optional[str]
    discount_type:       str
    discount_value:      float
    min_order_amount:    float
    max_discount_amount: Optional[float]
    valid_until:         Optional[datetime]
    applicable_to:       str

    model_config = ConfigDict(from_attributes=True)


class CouponPublicPaginatedResponse(BaseModel):
    total: int
    page:  int
    limit: int
    data:  List[CouponPublicResponse]

    model_config = ConfigDict(from_attributes=True)


# ── Validate request (user applies coupon at checkout) ────────────────────────

class CouponValidateRequest(BaseModel):
    coupon_code:   str
    order_amount:  float    # cart total before discount

    model_config = ConfigDict(from_attributes=True)


# ── Validate response ─────────────────────────────────────────────────────────

class CouponValidateResponse(BaseModel):
    coupon_code:    str
    coupon_title:   str
    discount_type:  str
    discount_value: float
    discount_given: float   # actual ₹ amount being deducted
    final_amount:   float   # order_amount - discount_given

    model_config = ConfigDict(from_attributes=True)


# ── Apply (called internally by order service after order is created) ─────────

class CouponApplyRequest(BaseModel):
    coupon_code:    str
    order_number:   str
    order_amount:   float

    model_config = ConfigDict(from_attributes=True)


# ── Usage history row (user's past coupon uses) ───────────────────────────────

class CouponUsageResponse(BaseModel):
    usage_uid:      int
    order_number:   str
    discount_given: float
    used_at:        datetime
    coupon_code:    str
    coupon_title:   str
    discount_type:  str
    discount_value: float

    model_config = ConfigDict(from_attributes=True)