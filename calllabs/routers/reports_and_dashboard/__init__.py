from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from calllabs.auth import get_current_active_user
from calllabs.auth.db_models import UserAuth
from calllabs.auth.dependencies import ADMIN_PRIVILEGED
from calllabs.services.reports_and_dashboard import ReportService
from calllabs.utils.database import get_db
from calllabs.auth.dependencies import REPORTS_ALL, REPORTS_OWN


router = APIRouter(prefix="/reports", tags=["Reports"])


# ════════════════════════════════════════════════════════
# ADMIN ENDPOINTS
# ════════════════════════════════════════════════════════

@router.get("/overview", dependencies=REPORTS_ALL)
async def get_overview(
    from_date: Optional[date] = Query(None, description="Filter start date YYYY-MM-DD"),
    to_date:   Optional[date] = Query(None, description="Filter end date   YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    """
    Admin dashboard KPIs:
    total orders, revenue, avg order value, collection type split,
    payment split, all status counts.
    """
    service = ReportService(db)
    return await service.get_overview(from_date=from_date, to_date=to_date)


@router.get("/daily_trend", dependencies=REPORTS_ALL)
async def get_daily_trend(
    days: int = Query(30, ge=7, le=365, description="Number of past days to include"),
    db: Session = Depends(get_db),
):
    """
    Admin: day-by-day orders and revenue for the last N days.
    Used for line/bar chart on the dashboard.
    """
    service = ReportService(db)
    return await service.get_daily_trend(days=days)


@router.get("/monthly_trend", dependencies=REPORTS_ALL)
async def get_monthly_trend(db: Session = Depends(get_db)):
    """
    Admin: month-by-month orders and revenue for the last 12 months.
    """
    service = ReportService(db)
    return await service.get_monthly_trend()


@router.get("/top_items", dependencies=REPORTS_ALL)
async def get_top_items(
    item_type: Optional[str] = Query(None, description="Filter: 'test' | 'category' | 'package'"),
    limit:     int           = Query(10,  ge=1, le=50),
    from_date: Optional[date] = Query(None),
    to_date:   Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Admin: top booked tests / categories / packages ranked by booking frequency.
    """
    service = ReportService(db)
    return await service.get_top_items(
        item_type=item_type,
        limit=limit,
        from_date=from_date,
        to_date=to_date,
    )


@router.get("/collection_type_breakdown", dependencies=REPORTS_ALL)
async def get_collection_type_breakdown(
    from_date: Optional[date] = Query(None),
    to_date:   Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Admin: revenue and order count split by home vs walk-in collection.
    """
    service = ReportService(db)
    return await service.get_collection_type_breakdown(from_date=from_date, to_date=to_date)


@router.get("/payment_method_breakdown", dependencies=REPORTS_ALL)
async def get_payment_method_breakdown(
    from_date: Optional[date] = Query(None),
    to_date:   Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Admin: revenue and count split by online vs COD payment.
    """
    service = ReportService(db)
    return await service.get_payment_method_breakdown(from_date=from_date, to_date=to_date)


@router.get("/status_distribution", dependencies=REPORTS_ALL)
async def get_status_distribution(
    from_date: Optional[date] = Query(None),
    to_date:   Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Admin: order count + percentage for each status. Ideal for a donut chart.
    """
    service = ReportService(db)
    return await service.get_status_distribution(from_date=from_date, to_date=to_date)


@router.get("/slot_popularity", dependencies=REPORTS_ALL)
async def get_slot_popularity(
    from_date: Optional[date] = Query(None),
    to_date:   Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Admin: which time slots get booked most for home collection.
    """
    service = ReportService(db)
    return await service.get_slot_popularity(from_date=from_date, to_date=to_date)


@router.get("/recent_orders", dependencies=REPORTS_ALL)
async def get_recent_orders(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """
    Admin: live feed of the most recent orders across all users.
    """
    service = ReportService(db)
    return await service.get_recent_orders(limit=limit)


# ════════════════════════════════════════════════════════
# USER ENDPOINTS  (patient sees only their own data)
# ════════════════════════════════════════════════════════

@router.get("/my_summary", dependencies=REPORTS_OWN)
async def get_my_order_summary(
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """
    Patient: personal order summary — total spent, total saved,
    completed / pending / cancelled counts, last order date.
    """
    service = ReportService(db)
    return await service.get_my_order_summary(username=current_user.username)


@router.get("/my_top_tests", dependencies=REPORTS_OWN)
async def get_my_top_tests(
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user),
):
    """
    Patient: the 5 tests / packages this user books most often.
    Useful for a 'Book Again' shortcut on the home screen.
    """
    service = ReportService(db)
    return await service.get_my_top_tests(username=current_user.username)