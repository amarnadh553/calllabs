import random
import string
from datetime import date

from fastapi import HTTPException
from sqlalchemy import text

from calllabs.sql.config.queries import ORDER_QUERIES
from calllabs.utils import generic_output_formatter
from calllabs.utils.messages.order_messages import OrderMessages
from calllabs.models.schemas.orders import (
    CheckoutRequest,
    UpdateOrderStatusRequest,
    UpdatePaymentRequest,
    OrderDetailResponse,
    OrderItemResponse,
)


# ── Allowed status transitions (state machine) ─────────────────────────────────
_ALLOWED_TRANSITIONS = {
    "pending": {"confirmed", "cancelled"},
    "confirmed": {"sample_collected", "cancelled"},
    "sample_collected": {"in_progress"},
    "in_progress": {"completed"},
    "completed": set(),
    "cancelled": {"refunded"},
    "refunded": set(),
}


def _generate_order_number() -> str:
    """Generates a unique-enough order number like CL-A3X9K2."""
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"CL-{suffix}"


class OrderService:
    def __init__(self, db):
        self.db = db

    # ── Checkout ───────────────────────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=OrderMessages.FAILED_CREATE_ORDER,
        message=OrderMessages.ORDER_CREATED,
    )
    async def checkout(self, username: str, request: CheckoutRequest):
        try:
            # 1. Read the user's cart
            cart = self.db.execute(
                text(ORDER_QUERIES["get_cart_for_checkout"]),
                {"username": username},
            ).mappings().fetchone()

            if not cart:
                raise HTTPException(status_code=400, detail=OrderMessages.CART_EMPTY)

            test_codes     = cart["test_codes"]     or []
            category_codes = cart["category_codes"] or []
            package_codes  = cart["package_codes"]  or []

            if not test_codes and not category_codes and not package_codes:
                raise HTTPException(status_code=400, detail=OrderMessages.CART_EMPTY)

            # 2. Validate home-collection required fields
            if request.collection_type == "home":
                required = [
                    request.address_line1,
                    request.city,
                    request.state,
                    request.pincode,
                    request.appointment_date,
                    request.slot_label,
                    request.slot_start_time,
                    request.slot_end_time,
                ]
                if not all(required):
                    raise HTTPException(
                        status_code=422,
                        detail=OrderMessages.HOME_COLLECTION_FIELDS_REQUIRED,
                    )
                if request.appointment_date < date.today():
                    raise HTTPException(
                        status_code=422,
                        detail=OrderMessages.INVALID_APPOINTMENT_DATE,
                    )

            # 3. Resolve item details from DB (never trust client prices)
            order_items = []

            if test_codes:
                rows = self.db.execute(
                    text(ORDER_QUERIES["get_tests_by_codes"]),
                    {"codes": test_codes},
                ).mappings().fetchall()
                for row in rows:
                    order_items.append({
                        "item_type":  "test",
                        "item_code":  row["test_code"],
                        "item_name":  row["test_name"],
                        "unit_price": float(row["test_striked_price"]),
                        "discount":   float(row["test_striked_price"]) - float(row["final_price"]),
                        "final_price": float(row["final_price"]),
                    })

            if category_codes:
                rows = self.db.execute(
                    text(ORDER_QUERIES["get_categories_by_codes"]),
                    {"codes": category_codes},
                ).mappings().fetchall()
                for row in rows:
                    order_items.append({
                        "item_type":  "category",
                        "item_code":  row["category_code"],
                        "item_name":  row["category_name"],
                        "unit_price": float(row["category_striked_price"]),
                        "discount":   float(row["category_striked_price"]) - float(row["final_price"]),
                        "final_price": float(row["final_price"]),
                    })

            if package_codes:
                rows = self.db.execute(
                    text(ORDER_QUERIES["get_packages_by_codes"]),
                    {"codes": package_codes},
                ).mappings().fetchall()
                for row in rows:
                    order_items.append({
                        "item_type":  "package",
                        "item_code":  row["package_code"],
                        "item_name":  row["package_name"],
                        "unit_price": float(row["package_striked_price"]),
                        "discount":   float(row["package_striked_price"]) - float(row["final_price"]),
                        "final_price": float(row["final_price"]),
                    })

            if not order_items:
                raise HTTPException(
                    status_code=400,
                    detail="None of the cart items were found in the system.",
                )

            # 4. Compute totals server-side
            subtotal        = sum(i["unit_price"]  for i in order_items)
            discount_amount = sum(i["discount"]    for i in order_items)
            total_amount    = sum(i["final_price"] for i in order_items)

            # 5. Generate unique order number
            order_number = _generate_order_number()
            while self.db.execute(
                text("SELECT 1 FROM metadata.orders WHERE order_number = :n"),
                {"n": order_number},
            ).fetchone():
                order_number = _generate_order_number()

            # 6. Insert the order row
            order_row = self.db.execute(
                text(ORDER_QUERIES["create_order"]),
                {
                    "order_number":    order_number,
                    "username":        username,
                    "collection_type": request.collection_type,
                    "appointment_date": request.appointment_date,
                    "address_line1":   request.address_line1,
                    "address_line2":   request.address_line2,
                    "city":            request.city,
                    "state":           request.state,
                    "pincode":         request.pincode,
                    "landmark":        request.landmark,
                    "slot_label":      request.slot_label,
                    "slot_start_time": request.slot_start_time,
                    "slot_end_time":   request.slot_end_time,
                    "subtotal":        subtotal,
                    "discount_amount": discount_amount,
                    "total_amount":    total_amount,
                    "coupon_code":     request.coupon_code,
                    "notes":           request.notes,
                    "payment_method":  request.payment_method,
                    "created_by":      username,
                    "updated_by":      username,
                },
            ).mappings().fetchone()

            order_uid = order_row["order_uid"]

            # 7. Insert order_items rows
            inserted_items = []
            for item in order_items:
                item_row = self.db.execute(
                    text(ORDER_QUERIES["create_order_item"]),
                    {"order_uid": order_uid, **item},
                ).mappings().fetchone()
                inserted_items.append(dict(item_row))

            # 8. Clear the cart
            self.db.execute(
                text(ORDER_QUERIES["clear_cart_after_checkout"]),
                {"username": username},
            )

            self.db.commit()

            # result = dict(order_row)
            # result["items"] = inserted_items
            if request.coupon_code:
                from calllabs.services.coupons import CouponService
                from calllabs.models.schemas.coupons import CouponApplyRequest
                coupon_service = CouponService(self.db)
                await coupon_service.apply_coupon(
                    request=CouponApplyRequest(
                        coupon_code=request.coupon_code,
                        order_number=order_row["order_number"],
                        order_amount=float(subtotal),
                    ),
                    username=username,
                )

            result = dict(order_row)
            result["items"] = inserted_items
            return result

        except HTTPException:
            self.db.rollback()
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))

    # ── User: my orders (paginated) ────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=OrderMessages.FAILED_FETCH_ORDERS,
        message=OrderMessages.ORDERS_FETCHED,
    )
    async def get_my_orders(self, username: str, page: int = 1, limit: int = 10):
        try:
            offset = (page - 1) * limit
            total  = self.db.execute(
                text(ORDER_QUERIES["count_my_orders"]),
                {"username": username},
            ).scalar()
            rows = self.db.execute(
                text(ORDER_QUERIES["get_my_orders"]),
                {"username": username, "limit": limit, "offset": offset},
            ).mappings().fetchall()
            data = [dict(row) for row in rows]
            return {"total": total, "page": page, "limit": limit, "data": data}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # ── User: single order detail ──────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=OrderMessages.FAILED_FETCH_ORDER,
        message=OrderMessages.ORDER_FETCHED,
    )
    async def get_order_detail(self, username: str, order_number: str):
        try:
            order = self.db.execute(
                text(ORDER_QUERIES["get_order_by_number"]),
                {"order_number": order_number, "username": username},
            ).mappings().fetchone()

            if not order:
                raise HTTPException(status_code=404, detail=OrderMessages.ORDER_NOT_FOUND)

            items = self.db.execute(
                text(ORDER_QUERIES["get_order_items"]),
                {"order_uid": order["order_uid"]},
            ).mappings().fetchall()

            result        = dict(order)
            result["items"] = [dict(i) for i in items]
            return result
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # ── User: cancel order ─────────────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=OrderMessages.FAILED_CANCEL_ORDER,
        message=OrderMessages.ORDER_CANCELLED,
    )
    async def cancel_order(self, username: str, order_number: str):
        try:
            result = self.db.execute(
                text(ORDER_QUERIES["cancel_order"]),
                {"order_number": order_number, "username": username},
            ).mappings().fetchone()

            if not result:
                # Order exists but wasn't cancellable, or doesn't belong to user
                order = self.db.execute(
                    text(ORDER_QUERIES["get_order_by_number"]),
                    {"order_number": order_number, "username": username},
                ).mappings().fetchone()
                if not order:
                    raise HTTPException(status_code=404, detail=OrderMessages.ORDER_NOT_FOUND)
                raise HTTPException(status_code=409, detail=OrderMessages.CANCEL_NOT_ALLOWED)

            self.db.commit()
            return dict(result)
        except HTTPException:
            self.db.rollback()
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))

    # ── User: update payment result ────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=OrderMessages.FAILED_UPDATE_PAYMENT,
        message=OrderMessages.PAYMENT_UPDATED,
    )
    async def update_payment(
        self, username: str, order_number: str, request: UpdatePaymentRequest
    ):
        try:
            result = self.db.execute(
                text(ORDER_QUERIES["update_payment_status"]),
                {
                    "payment_status":    request.payment_status,
                    "payment_reference": request.payment_reference,
                    "order_number":      order_number,
                    "username":          username,
                    "updated_by":        username,
                },
            ).mappings().fetchone()

            if not result:
                raise HTTPException(status_code=404, detail=OrderMessages.ORDER_NOT_FOUND)

            self.db.commit()
            return dict(result)
        except HTTPException:
            self.db.rollback()
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))

    # ── Admin: all orders (paginated) ──────────────────────────────────────────

    @generic_output_formatter(
        failed_message=OrderMessages.FAILED_FETCH_ORDERS,
        message=OrderMessages.ORDERS_FETCHED,
    )
    async def get_all_orders(self, page: int = 1, limit: int = 10):
        try:
            offset = (page - 1) * limit
            total  = self.db.execute(
                text(ORDER_QUERIES["count_all_orders"])
            ).scalar()
            rows = self.db.execute(
                text(ORDER_QUERIES["get_all_orders"]),
                {"limit": limit, "offset": offset},
            ).mappings().fetchall()
            data = [dict(row) for row in rows]
            return {"total": total, "page": page, "limit": limit, "data": data}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # ── Admin: single order detail ─────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=OrderMessages.FAILED_FETCH_ORDER,
        message=OrderMessages.ORDER_FETCHED,
    )
    async def get_order_detail_admin(self, order_number: str):
        try:
            order = self.db.execute(
                text(ORDER_QUERIES["get_order_by_number_admin"]),
                {"order_number": order_number},
            ).mappings().fetchone()

            if not order:
                raise HTTPException(status_code=404, detail=OrderMessages.ORDER_NOT_FOUND)

            items = self.db.execute(
                text(ORDER_QUERIES["get_order_items"]),
                {"order_uid": order["order_uid"]},
            ).mappings().fetchall()

            result          = dict(order)
            result["items"] = [dict(i) for i in items]
            return result
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # ── Admin: update order status ─────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=OrderMessages.FAILED_UPDATE_STATUS,
        message=OrderMessages.ORDER_STATUS_UPDATED,
    )
    async def update_order_status(
        self, order_number: str, request: UpdateOrderStatusRequest, admin_username: str
    ):
        try:
            # Fetch current status first
            current = self.db.execute(
                text("SELECT order_status FROM metadata.orders WHERE order_number = :order_number"),
                {"order_number": order_number},
            ).mappings().fetchone()

            if not current:
                raise HTTPException(status_code=404, detail=OrderMessages.ORDER_NOT_FOUND)

            allowed = _ALLOWED_TRANSITIONS.get(current["order_status"], set())
            if request.order_status not in allowed:
                raise HTTPException(
                    status_code=409,
                    detail=(
                        f"{OrderMessages.INVALID_STATUS_TRANSITION} "
                        f"'{current['order_status']}' → '{request.order_status}'. "
                        f"Allowed: {list(allowed) or 'none'}"
                    ),
                )

            result = self.db.execute(
                text(ORDER_QUERIES["update_order_status"]),
                {
                    "order_status": request.order_status,
                    "order_number": order_number,
                    "updated_by":   admin_username,
                },
            ).mappings().fetchone()

            self.db.commit()
            return dict(result)
        except HTTPException:
            self.db.rollback()
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))