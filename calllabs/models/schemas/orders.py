from pydantic import BaseModel, ConfigDict, field_validator
from datetime import date, datetime, time
from typing import List, Optional, Generic, TypeVar

T = TypeVar("T")


# ── Nested: one item inside an order ──────────────────────────────────────────

class OrderItemResponse(BaseModel):
    item_uid:    int
    order_uid:   int
    item_type:   str                        # 'test' | 'category' | 'package'
    item_code:   str
    item_name:   str
    unit_price:  float
    discount:    float
    final_price: float

    model_config = ConfigDict(from_attributes=True)


# ── Checkout request (what the user POSTs) ────────────────────────────────────

class CheckoutRequest(BaseModel):
    collection_type:  str = "home"          # 'home' | 'walkin'

    # Required for home collection
    appointment_date: Optional[date]  = None
    address_line1:    Optional[str]   = None
    address_line2:    Optional[str]   = None
    city:             Optional[str]   = None
    state:            Optional[str]   = None
    pincode:          Optional[str]   = None
    landmark:         Optional[str]   = None
    slot_label:       Optional[str]   = None   # e.g. "Morning (7 AM – 10 AM)"
    slot_start_time:  Optional[str]   = None   # "07:00"
    slot_end_time:    Optional[str]   = None   # "10:00"

    payment_method:   str             = "online"   # 'online' | 'cod'
    coupon_code:      Optional[str]   = None
    notes:            Optional[str]   = None

    @field_validator("collection_type")
    @classmethod
    def validate_collection_type(cls, v):
        if v not in ("home", "walkin"):
            raise ValueError("collection_type must be 'home' or 'walkin'")
        return v

    @field_validator("payment_method")
    @classmethod
    def validate_payment_method(cls, v):
        if v not in ("online", "cod"):
            raise ValueError("payment_method must be 'online' or 'cod'")
        return v

    model_config = ConfigDict(from_attributes=True)


# ── Admin: update order status ────────────────────────────────────────────────

class UpdateOrderStatusRequest(BaseModel):
    order_status: str

    @field_validator("order_status")
    @classmethod
    def validate_status(cls, v):
        allowed = {"pending","confirmed","sample_collected","in_progress","completed","cancelled","refunded"}
        if v not in allowed:
            raise ValueError(f"order_status must be one of {allowed}")
        return v

    model_config = ConfigDict(from_attributes=True)


# ── User: update payment result ───────────────────────────────────────────────

class UpdatePaymentRequest(BaseModel):
    payment_status:    str
    payment_reference: Optional[str] = None

    @field_validator("payment_status")
    @classmethod
    def validate_payment_status(cls, v):
        if v not in ("pending","paid","failed","refunded"):
            raise ValueError("payment_status must be pending | paid | failed | refunded")
        return v

    model_config = ConfigDict(from_attributes=True)


# ── Response: summary row (used in list views) ────────────────────────────────

class OrderSummaryResponse(BaseModel):
    order_uid:       int
    order_number:    str
    collection_type: str
    appointment_date: Optional[date]
    total_amount:    float
    order_status:    str
    payment_status:  str
    payment_method:  str
    created_at:      datetime

    model_config = ConfigDict(from_attributes=True)


# ── Response: full order detail ───────────────────────────────────────────────

class OrderDetailResponse(BaseModel):
    order_uid:         int
    order_number:      str
    username:          str
    collection_type:   str
    appointment_date:  Optional[date]
    address_line1:     Optional[str]
    address_line2:     Optional[str]
    city:              Optional[str]
    state:             Optional[str]
    pincode:           Optional[str]
    landmark:          Optional[str]
    slot_label:        Optional[str]
    slot_start_time:   Optional[time]
    slot_end_time:     Optional[time]
    subtotal:          float
    discount_amount:   float
    total_amount:      float
    coupon_code:       Optional[str]
    notes:             Optional[str]
    order_status:      str
    payment_status:    str
    payment_method:    str
    payment_reference: Optional[str]
    created_at:        datetime
    updated_at:        datetime
    items:             List[OrderItemResponse] = []

    model_config = ConfigDict(from_attributes=True)


# ── Admin response: order row with user info ──────────────────────────────────

class AdminOrderSummaryResponse(BaseModel):
    order_uid:        int
    order_number:     str
    username:         str
    first_name:       Optional[str]
    last_name:        Optional[str]
    phone_number:     Optional[int]
    collection_type:  str
    appointment_date: Optional[date]
    total_amount:     float
    order_status:     str
    payment_status:   str
    created_at:       datetime

    model_config = ConfigDict(from_attributes=True)


# ── Paginated wrappers ────────────────────────────────────────────────────────

class OrdersPaginatedResponse(BaseModel):
    total: int
    page:  int
    limit: int
    data:  List[OrderSummaryResponse]

class AdminOrdersPaginatedResponse(BaseModel):
    total: int
    page:  int
    limit: int
    data:  List[AdminOrderSummaryResponse]