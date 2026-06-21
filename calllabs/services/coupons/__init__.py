from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from calllabs.exceptions import ConflictException
from calllabs.sql.config.queries import COUPON_QUERIES
from calllabs.utils import generic_output_formatter
from calllabs.utils.messages.coupon_messages import CouponMessages
from calllabs.models.schemas.coupons import (
    CouponCreate,
    CouponUpdate,
    CouponResponse,
    CouponPaginatedResponse,
    CouponPublicResponse,
    CouponPublicPaginatedResponse,
    CouponValidateRequest,
    CouponValidateResponse,
    CouponApplyRequest,
    CouponUsageResponse,
)
from calllabs.telemetry import trace_calls


class CouponService:
    def __init__(self, db: Session):
        self.db = db

    # ════════════════════════════════════════════════════════
    # ADMIN: CRUD
    # ════════════════════════════════════════════════════════

    @generic_output_formatter(
        failed_message=CouponMessages.FAILED_CREATE_COUPON,
        message=CouponMessages.COUPON_CREATED,
    )
    @trace_calls(args=[2])
    async def create_coupon(self, request: CouponCreate, created_by: str = "admin"):
        # Check duplicate code
        exists = self.db.execute(
            text(COUPON_QUERIES["check_existing"]),
            {"coupon_code": request.coupon_code.upper().strip()},
        ).fetchone()
        if exists:
            raise ConflictException(CouponMessages.COUPON_ALREADY_EXISTS)

        params = request.model_dump()
        params["coupon_code"] = params["coupon_code"].upper().strip()
        params["created_by"]  = created_by
        params["updated_by"]  = created_by

        row = self.db.execute(
            text(COUPON_QUERIES["create_coupon"]), params
        ).fetchone()
        self.db.commit()
        return dict(row._mapping)

    # ── Get all (admin — sees everything including inactive) ──────────────────

    @generic_output_formatter(
        failed_message=CouponMessages.FAILED_FETCH_COUPONS,
        message=CouponMessages.ALL_COUPONS_FETCHED,
    )
    @trace_calls(args=[1, 2])
    async def get_all_coupons(self, page: int = 1, limit: int = 10):
        offset = (page - 1) * limit
        total = self.db.execute(
            text(COUPON_QUERIES["count_all_coupons"])
        ).scalar()
        rows = self.db.execute(
            text(COUPON_QUERIES["get_all_coupons"]),
            {"limit": limit, "offset": offset},
        ).fetchall()
        data = [dict(row._mapping) for row in rows]
        return CouponPaginatedResponse(total=total, page=page, limit=limit, data=data)

    # ── Get single by code (admin) ────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=CouponMessages.FAILED_FETCH_COUPON,
        message=CouponMessages.COUPON_FETCHED,
    )
    @trace_calls(args=[1])
    async def get_coupon_by_code(self, coupon_code: str):
        row = self.db.execute(
            text(COUPON_QUERIES["get_coupon_by_code"]),
            {"coupon_code": coupon_code.upper().strip()},
        ).fetchone()
        if not row:
            raise Exception(CouponMessages.COUPON_NOT_FOUND)
        return dict(row._mapping)

    # ── Update ────────────────────────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=CouponMessages.FAILED_UPDATE_COUPON,
        message=CouponMessages.COUPON_UPDATED,
    )
    @trace_calls(args=[1, 3])
    async def update_coupon_by_code(
        self, coupon_code: str, request: CouponUpdate, updated_by: str = "admin"
    ):
        params = {
            "coupon_code": coupon_code.upper().strip(),
            "updated_by":  updated_by,
            **request.model_dump(),
        }
        row = self.db.execute(
            text(COUPON_QUERIES["update_coupon_by_code"]), params
        ).fetchone()
        if not row:
            raise Exception(CouponMessages.COUPON_NOT_FOUND)
        self.db.commit()
        return dict(row._mapping)

    # ── Delete ────────────────────────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=CouponMessages.FAILED_DELETE_COUPON,
        message=CouponMessages.COUPON_DELETED,
    )
    @trace_calls(args=[1])
    async def delete_coupon_by_code(self, coupon_code: str):
        row = self.db.execute(
            text(COUPON_QUERIES["delete_coupon_by_code"]),
            {"coupon_code": coupon_code.upper().strip()},
        ).fetchone()
        if not row:
            raise Exception(CouponMessages.COUPON_NOT_FOUND)
        self.db.commit()
        return dict(row._mapping)

    # ── Toggle active/inactive ────────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=CouponMessages.FAILED_TOGGLE_COUPON,
        message=CouponMessages.COUPON_STATUS_TOGGLED,
    )
    @trace_calls(args=[1, 2])
    async def toggle_coupon_status(self, coupon_code: str, updated_by: str = "admin"):
        row = self.db.execute(
            text(COUPON_QUERIES["toggle_coupon_status"]),
            {"coupon_code": coupon_code.upper().strip(), "updated_by": updated_by},
        ).fetchone()
        if not row:
            raise Exception(CouponMessages.COUPON_NOT_FOUND)
        self.db.commit()
        return dict(row._mapping)

    # ════════════════════════════════════════════════════════
    # USER: VALIDATE (called from checkout UI before placing order)
    # ════════════════════════════════════════════════════════

    @generic_output_formatter(
        failed_message=CouponMessages.FAILED_VALIDATE_COUPON,
        message=CouponMessages.COUPON_VALID,
    )
    @trace_calls(args=[2])
    async def validate_coupon(self, request: CouponValidateRequest, username: str):
        coupon_code = request.coupon_code.upper().strip()

        # 1. Check coupon exists, is active, not expired, not exhausted
        coupon = self.db.execute(
            text(COUPON_QUERIES["validate_coupon"]),
            {"coupon_code": coupon_code},
        ).fetchone()

        if not coupon:
            raise HTTPException(status_code=400, detail=CouponMessages.COUPON_INVALID)

        coupon = dict(coupon._mapping)

        # 2. Check minimum order amount
        if request.order_amount < float(coupon["min_order_amount"]):
            raise HTTPException(
                status_code=400,
                detail=f"{CouponMessages.COUPON_MIN_ORDER} "
                       f"Minimum order: ₹{coupon['min_order_amount']:.2f}",
            )

        # 3. Check per-user usage limit
        usage_count = self.db.execute(
            text(COUPON_QUERIES["get_user_usage_count"]),
            {"coupon_uid": coupon["coupon_uid"], "username": username},
        ).scalar()

        if usage_count >= coupon["max_uses_per_user"]:
            raise HTTPException(status_code=400, detail=CouponMessages.COUPON_USER_LIMIT)

        # 4. Calculate actual discount
        discount_given = self._calculate_discount(
            discount_type=coupon["discount_type"],
            discount_value=float(coupon["discount_value"]),
            order_amount=request.order_amount,
            max_discount=float(coupon["max_discount_amount"]) if coupon["max_discount_amount"] else None,
        )

        final_amount = max(0.0, request.order_amount - discount_given)

        return CouponValidateResponse(
            coupon_code=coupon["coupon_code"],
            coupon_title=coupon["coupon_title"],
            discount_type=coupon["discount_type"],
            discount_value=float(coupon["discount_value"]),
            discount_given=round(discount_given, 2),
            final_amount=round(final_amount, 2),
        )

    # ════════════════════════════════════════════════════════
    # INTERNAL: APPLY (called by OrderService after order is created)
    # ════════════════════════════════════════════════════════

    @generic_output_formatter(
        failed_message=CouponMessages.FAILED_APPLY_COUPON,
        message=CouponMessages.COUPON_APPLIED,
    )
    @trace_calls(args=[2])
    async def apply_coupon(self, request: CouponApplyRequest, username: str):
        """
        Called internally by OrderService after the order row is committed.
        Records usage and increments the global counter.
        This method is also usable directly via the internal endpoint.
        """
        coupon_code = request.coupon_code.upper().strip()

        # Re-validate (defensive — prevents race conditions)
        coupon = self.db.execute(
            text(COUPON_QUERIES["validate_coupon"]),
            {"coupon_code": coupon_code},
        ).fetchone()

        if not coupon:
            raise HTTPException(status_code=400, detail=CouponMessages.COUPON_INVALID)

        coupon = dict(coupon._mapping)

        discount_given = self._calculate_discount(
            discount_type=coupon["discount_type"],
            discount_value=float(coupon["discount_value"]),
            order_amount=request.order_amount,
            max_discount=float(coupon["max_discount_amount"]) if coupon["max_discount_amount"] else None,
        )

        # Record per-user usage
        usage_row = self.db.execute(
            text(COUPON_QUERIES["record_coupon_usage"]),
            {
                "coupon_uid":     coupon["coupon_uid"],
                "username":       username,
                "order_number":   request.order_number,
                "discount_given": round(discount_given, 2),
            },
        ).fetchone()

        # Increment global used_count
        self.db.execute(
            text(COUPON_QUERIES["increment_used_count"]),
            {"coupon_uid": coupon["coupon_uid"]},
        )

        self.db.commit()
        return dict(usage_row._mapping)

    # ════════════════════════════════════════════════════════
    # USER: BROWSE & HISTORY
    # ════════════════════════════════════════════════════════

    @generic_output_formatter(
        failed_message=CouponMessages.FAILED_FETCH_ACTIVE,
        message=CouponMessages.ACTIVE_COUPONS_FETCHED,
    )
    @trace_calls(args=[1, 2])
    async def get_active_coupons(self, page: int = 1, limit: int = 10):
        offset = (page - 1) * limit
        total  = self.db.execute(
            text(COUPON_QUERIES["count_active_coupons"])
        ).scalar()
        rows = self.db.execute(
            text(COUPON_QUERIES["get_active_coupons_for_user"]),
            {"limit": limit, "offset": offset},
        ).fetchall()
        data = [dict(row._mapping) for row in rows]
        return CouponPublicPaginatedResponse(total=total, page=page, limit=limit, data=data)

    @generic_output_formatter(
        failed_message=CouponMessages.FAILED_FETCH_HISTORY,
        message=CouponMessages.COUPON_HISTORY_FETCHED,
    )
    @trace_calls(args=[1])
    async def get_my_coupon_history(self, username: str):
        rows = self.db.execute(
            text(COUPON_QUERIES["get_my_coupon_history"]),
            {"username": username},
        ).fetchall()
        data = [dict(row._mapping) for row in rows]
        return data

    # ════════════════════════════════════════════════════════
    # PRIVATE HELPER
    # ════════════════════════════════════════════════════════

    @staticmethod
    def _calculate_discount(
        discount_type: str,
        discount_value: float,
        order_amount: float,
        max_discount: float | None,
    ) -> float:
        """
        Returns the actual ₹ discount to deduct from order_amount.
        Applies max_discount cap for percentage coupons.
        """
        if discount_type == "flat":
            return min(discount_value, order_amount)

        # percentage
        discount = (discount_value / 100.0) * order_amount
        if max_discount is not None:
            discount = min(discount, max_discount)
        return discount
    
