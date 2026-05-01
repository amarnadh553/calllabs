from pydantic import BaseModel, ConfigDict
from datetime import date, datetime
from typing import List, Optional


# ── Overview KPI ──────────────────────────────────────────────────────────────

class OverviewResponse(BaseModel):
    total_orders:               int
    pending_orders:             int
    confirmed_orders:           int
    sample_collected_orders:    int
    in_progress_orders:         int
    completed_orders:           int
    cancelled_orders:           int
    refunded_orders:            int
    total_revenue:              float
    total_discount:             float
    avg_order_value:            float
    home_collection_count:      int
    walkin_count:               int
    paid_orders:                int
    payment_pending_orders:     int
    online_payment_count:       int
    cod_count:                  int

    model_config = ConfigDict(from_attributes=True)


# ── Daily Trend ───────────────────────────────────────────────────────────────

class DailyTrendRow(BaseModel):
    order_date:         date
    total_orders:       int
    completed_orders:   int
    cancelled_orders:   int
    revenue:            float

    model_config = ConfigDict(from_attributes=True)


class DailyTrendResponse(BaseModel):
    days:   int
    data:   List[DailyTrendRow]

    model_config = ConfigDict(from_attributes=True)


# ── Monthly Trend ─────────────────────────────────────────────────────────────

class MonthlyTrendRow(BaseModel):
    month:              str     # "YYYY-MM"
    total_orders:       int
    completed_orders:   int
    revenue:            float

    model_config = ConfigDict(from_attributes=True)


class MonthlyTrendResponse(BaseModel):
    data: List[MonthlyTrendRow]

    model_config = ConfigDict(from_attributes=True)


# ── Top Tests / Categories / Packages ─────────────────────────────────────────

class TopItemRow(BaseModel):
    item_code:      Optional[str]
    item_name:      str
    item_type:      str             # 'test' | 'category' | 'package'
    booking_count:  int
    total_revenue:  float
    avg_price:      float

    model_config = ConfigDict(from_attributes=True)


class TopItemsResponse(BaseModel):
    item_type:  Optional[str]       # filter applied, None = all
    limit:      int
    data:       List[TopItemRow]

    model_config = ConfigDict(from_attributes=True)


# ── Collection Type Breakdown ─────────────────────────────────────────────────

class CollectionTypeRow(BaseModel):
    collection_type:    str
    order_count:        int
    revenue:            float
    avg_order_value:    float

    model_config = ConfigDict(from_attributes=True)


class CollectionTypeResponse(BaseModel):
    data: List[CollectionTypeRow]

    model_config = ConfigDict(from_attributes=True)


# ── Payment Method Breakdown ──────────────────────────────────────────────────

class PaymentMethodRow(BaseModel):
    payment_method: str
    order_count:    int
    revenue:        float

    model_config = ConfigDict(from_attributes=True)


class PaymentMethodResponse(BaseModel):
    data: List[PaymentMethodRow]

    model_config = ConfigDict(from_attributes=True)


# ── Status Distribution ───────────────────────────────────────────────────────

class StatusDistributionRow(BaseModel):
    order_status:   str
    order_count:    int
    percentage:     float

    model_config = ConfigDict(from_attributes=True)


class StatusDistributionResponse(BaseModel):
    data: List[StatusDistributionRow]

    model_config = ConfigDict(from_attributes=True)


# ── Slot Popularity ───────────────────────────────────────────────────────────

class SlotPopularityRow(BaseModel):
    slot_label:     str
    booking_count:  int
    revenue:        float

    model_config = ConfigDict(from_attributes=True)


class SlotPopularityResponse(BaseModel):
    data: List[SlotPopularityRow]

    model_config = ConfigDict(from_attributes=True)


# ── Recent Orders (admin live feed) ──────────────────────────────────────────

class RecentOrderRow(BaseModel):
    order_uid:      int
    order_number:   str
    username:       str
    first_name:     Optional[str]
    last_name:      Optional[str]
    collection_type: str
    total_amount:   float
    order_status:   str
    payment_status: str
    created_at:     datetime

    model_config = ConfigDict(from_attributes=True)


class RecentOrdersResponse(BaseModel):
    limit:  int
    data:   List[RecentOrderRow]

    model_config = ConfigDict(from_attributes=True)


# ── User: personal summary ────────────────────────────────────────────────────

class MyOrderSummaryResponse(BaseModel):
    total_orders:       int
    completed_orders:   int
    pending_orders:     int
    cancelled_orders:   int
    total_spent:        float
    total_saved:        float
    last_order_at:      Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


class MyTopTestRow(BaseModel):
    item_code:      Optional[str]
    item_name:      str
    item_type:      str
    booking_count:  int
    total_spent:    float

    model_config = ConfigDict(from_attributes=True)


class MyTopTestsResponse(BaseModel):
    data: List[MyTopTestRow]

    model_config = ConfigDict(from_attributes=True)