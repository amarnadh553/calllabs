from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from calllabs.utils.database import get_db
from calllabs.services.packages.packages import PackageService
from calllabs.models.schemas.packages import PackageCreate, PackageUpdate
from calllabs.auth.role_dependencies import ADMIN_PRIVILEGED, ADMIN_PATIENT_PRIVILEGED
from calllabs.auth.db_models import UserAuth
from calllabs.auth import get_current_active_user
from calllabs.utils.utilities import measure_latency


router = APIRouter(prefix="/packages", tags=["Packages"])

# ✅ Create package (Admin only)
@router.post("/create_package", dependencies=ADMIN_PRIVILEGED)
async def create_package(
    request: PackageCreate,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user)
):
    service = PackageService(db)
    return await service.create_package(request, current_user)


@router.get("/get_all_packages", dependencies=ADMIN_PATIENT_PRIVILEGED)
@measure_latency
async def get_packages(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db)
):
    """
    Fetch all active packages with pagination.
    """
    service = PackageService(db)
    return await service.get_all_packages(page, limit)


# ✅ Get package by package_code (Admin + Patient)
@router.get("/package/{package_code}", dependencies=ADMIN_PATIENT_PRIVILEGED)
async def get_package_by_code(
    package_code: str,
    db: Session = Depends(get_db)
):
    service = PackageService(db)
    return await service.get_package_by_code(package_code)


# ✅ Update package by package_code (Admin only)
@router.put("/package/{package_code}", dependencies=ADMIN_PRIVILEGED)
async def update_package_by_code(
    package_code: str,
    request: PackageUpdate,
    db: Session = Depends(get_db),
    current_user: UserAuth = Depends(get_current_active_user)
):
    service = PackageService(db)
    return await service.update_package_by_package_code(package_code, request, current_user)


# ✅ Delete package by package_code (Admin only)
@router.delete("/package/{package_code}", dependencies=ADMIN_PRIVILEGED)
async def delete_package_by_code(
    package_code: str,
    db: Session = Depends(get_db),
):
    service = PackageService(db)
    return await service.delete_package_by_package_code(package_code)
