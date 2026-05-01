from datetime import date
from typing import Optional

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from calllabs.sql.config.queries import REPORT_QUERIES
from calllabs.utils import generic_output_formatter
from calllabs.utils.messages.report_and_dashboard_messages import ReportMessages
from calllabs.models.schemas.orders_and_packages import (
    OverviewResponse,
    DailyTrendRow,
    DailyTrendResponse,
    MonthlyTrendRow,
    MonthlyTrendResponse,
    TopItemRow,
    TopItemsResponse,
    CollectionTypeRow,
    CollectionTypeResponse,
    PaymentMethodRow,
    PaymentMethodResponse,
    StatusDistributionRow,
    StatusDistributionResponse,
    SlotPopularityRow,
    SlotPopularityResponse,
    RecentOrderRow,
    RecentOrdersResponse,
    MyOrderSummaryResponse,
    MyTopTestRow,
    MyTopTestsResponse,
)


class ReportService:
    def __init__(self, db: Session):
        self.db = db

    # ── Admin: overview KPI ───────────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=ReportMessages.FAILED_FETCH_OVERVIEW,
        message=ReportMessages.OVERVIEW_FETCHED,
    )
    async def get_overview(
        self,
        from_date: Optional[date] = None,
        to_date: Optional[date] = None,
    ):
        row = self.db.execute(
            text(REPORT_QUERIES["get_overview"]),
            {
                "from_date": str(from_date) if from_date else None,
                "to_date":   str(to_date)   if to_date   else None,
            },
        ).mappings().fetchone()

        if not row:
            raise HTTPException(status_code=500, detail="No overview data returned")

        return OverviewResponse.model_validate(dict(row))

    # ── Admin: daily trend ────────────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=ReportMessages.FAILED_FETCH_DAILY_TREND,
        message=ReportMessages.DAILY_TREND_FETCHED,
    )
    async def get_daily_trend(self, days: int = 30):
        rows = self.db.execute(
            text(REPORT_QUERIES["get_daily_trend_param"]),
            {"days": days},
        ).mappings().fetchall()

        data = [DailyTrendRow.model_validate(dict(row)) for row in rows]
        return DailyTrendResponse(days=days, data=data)

    # ── Admin: monthly trend ──────────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=ReportMessages.FAILED_FETCH_MONTHLY_TREND,
        message=ReportMessages.MONTHLY_TREND_FETCHED,
    )
    async def get_monthly_trend(self):
        rows = self.db.execute(
            text(REPORT_QUERIES["get_monthly_trend"])
        ).mappings().fetchall()

        data = [MonthlyTrendRow.model_validate(dict(row)) for row in rows]
        return MonthlyTrendResponse(data=data)

    # ── Admin: top booked items ───────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=ReportMessages.FAILED_FETCH_TOP_ITEMS,
        message=ReportMessages.TOP_ITEMS_FETCHED,
    )
    async def get_top_items(
        self,
        item_type: Optional[str] = None,  # 'test' | 'category' | 'package' | None
        limit: int = 10,
        from_date: Optional[date] = None,
        to_date: Optional[date] = None,
    ):
        if item_type and item_type not in ("test", "category", "package"):
            raise HTTPException(
                status_code=422,
                detail="item_type must be 'test', 'category', or 'package'",
            )

        rows = self.db.execute(
            text(REPORT_QUERIES["get_top_tests"]),
            {
                "item_type": item_type,
                "limit":     limit,
                "from_date": str(from_date) if from_date else None,
                "to_date":   str(to_date)   if to_date   else None,
            },
        ).mappings().fetchall()

        data = [TopItemRow.model_validate(dict(row)) for row in rows]
        return TopItemsResponse(item_type=item_type, limit=limit, data=data)

    # ── Admin: collection type breakdown ──────────────────────────────────────

    @generic_output_formatter(
        failed_message=ReportMessages.FAILED_FETCH_COLLECTION,
        message=ReportMessages.COLLECTION_TYPE_FETCHED,
    )
    async def get_collection_type_breakdown(
        self,
        from_date: Optional[date] = None,
        to_date: Optional[date] = None,
    ):
        rows = self.db.execute(
            text(REPORT_QUERIES["get_revenue_by_collection_type"]),
            {
                "from_date": str(from_date) if from_date else None,
                "to_date":   str(to_date)   if to_date   else None,
            },
        ).mappings().fetchall()

        data = [CollectionTypeRow.model_validate(dict(row)) for row in rows]
        return CollectionTypeResponse(data=data)

    # ── Admin: payment method breakdown ───────────────────────────────────────

    @generic_output_formatter(
        failed_message=ReportMessages.FAILED_FETCH_PAYMENT,
        message=ReportMessages.PAYMENT_METHOD_FETCHED,
    )
    async def get_payment_method_breakdown(
        self,
        from_date: Optional[date] = None,
        to_date: Optional[date] = None,
    ):
        rows = self.db.execute(
            text(REPORT_QUERIES["get_revenue_by_payment_method"]),
            {
                "from_date": str(from_date) if from_date else None,
                "to_date":   str(to_date)   if to_date   else None,
            },
        ).mappings().fetchall()

        data = [PaymentMethodRow.model_validate(dict(row)) for row in rows]
        return PaymentMethodResponse(data=data)

    # ── Admin: order status distribution ──────────────────────────────────────

    @generic_output_formatter(
        failed_message=ReportMessages.FAILED_FETCH_STATUS_DISTRIBUTION,
        message=ReportMessages.STATUS_DISTRIBUTION_FETCHED,
    )
    async def get_status_distribution(
        self,
        from_date: Optional[date] = None,
        to_date: Optional[date] = None,
    ):
        rows = self.db.execute(
            text(REPORT_QUERIES["get_status_distribution"]),
            {
                "from_date": str(from_date) if from_date else None,
                "to_date":   str(to_date)   if to_date   else None,
            },
        ).mappings().fetchall()

        data = [StatusDistributionRow.model_validate(dict(row)) for row in rows]
        return StatusDistributionResponse(data=data)

    # ── Admin: slot popularity ────────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=ReportMessages.FAILED_FETCH_SLOT_POPULARITY,
        message=ReportMessages.SLOT_POPULARITY_FETCHED,
    )
    async def get_slot_popularity(
        self,
        from_date: Optional[date] = None,
        to_date: Optional[date] = None,
    ):
        rows = self.db.execute(
            text(REPORT_QUERIES["get_slot_popularity"]),
            {
                "from_date": str(from_date) if from_date else None,
                "to_date":   str(to_date)   if to_date   else None,
            },
        ).mappings().fetchall()

        data = [SlotPopularityRow.model_validate(dict(row)) for row in rows]
        return SlotPopularityResponse(data=data)

    # ── Admin: recent orders live feed ────────────────────────────────────────

    @generic_output_formatter(
        failed_message=ReportMessages.FAILED_FETCH_RECENT_ORDERS,
        message=ReportMessages.RECENT_ORDERS_FETCHED,
    )
    async def get_recent_orders(self, limit: int = 10):
        rows = self.db.execute(
            text(REPORT_QUERIES["get_recent_orders"]),
            {"limit": limit},
        ).mappings().fetchall()

        data = [RecentOrderRow.model_validate(dict(row)) for row in rows]
        return RecentOrdersResponse(limit=limit, data=data)

    # ── User: personal order summary ──────────────────────────────────────────

    @generic_output_formatter(
        failed_message=ReportMessages.FAILED_FETCH_MY_SUMMARY,
        message=ReportMessages.MY_SUMMARY_FETCHED,
    )
    async def get_my_order_summary(self, username: str):
        row = self.db.execute(
            text(REPORT_QUERIES["get_my_order_summary"]),
            {"username": username},
        ).mappings().fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="No order data found for user")

        return MyOrderSummaryResponse.model_validate(dict(row))

    # ── User: personal top tests ──────────────────────────────────────────────

    @generic_output_formatter(
        failed_message=ReportMessages.FAILED_FETCH_MY_TOP_TESTS,
        message=ReportMessages.MY_TOP_TESTS_FETCHED,
    )
    async def get_my_top_tests(self, username: str):
        rows = self.db.execute(
            text(REPORT_QUERIES["get_my_top_tests"]),
            {"username": username},
        ).mappings().fetchall()

        data = [MyTopTestRow.model_validate(dict(row)) for row in rows]
        return MyTopTestsResponse(data=data)