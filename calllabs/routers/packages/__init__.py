# Third-party libraries
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, Query

# internal imports
from calllabs.utils.database import get_db
from calllabs.auth.db_models import UserAuth
from calllabs.auth import get_current_active_user
from calllabs.services.packages.packages import PackageService
from calllabs.models.schemas.packages import PackageCreate, PackageUpdate
from calllabs.auth.dependencies import ADMIN_PRIVILEGED, ADMIN_PATIENT_PRIVILEGED
from calllabs.auth.dependencies import PACKAGES_CREATE, PACKAGES_READ, PACKAGES_UPDATE, PACKAGES_DELETE

router = APIRouter(prefix="/packages", tags=["Packages"])

@router.post("/create_package", dependencies=PACKAGES_CREATE)
async def create_package(request: PackageCreate, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = PackageService(db)
    return await service.create_package(request, current_user)


@router.get("/get_all_packages", dependencies=PACKAGES_READ)
async def get_packages(page: int = Query(1, ge=1), limit: int = Query(10, ge=1), db: Session = Depends(get_db)):
    service = PackageService(db)
    return await service.get_all_packages(page, limit)

@router.get("/package/{package_code}", dependencies=PACKAGES_READ)
async def get_package_by_code(package_code: str, db: Session = Depends(get_db)):
    service = PackageService(db)
    return await service.get_package_by_code(package_code)


@router.put("/package/{package_code}", dependencies=PACKAGES_UPDATE)
async def update_package_by_code(package_code: str, request: PackageUpdate, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = PackageService(db)
    return await service.update_package_by_package_code(package_code, request, current_user)

@router.delete("/package/{package_code}", dependencies=PACKAGES_DELETE)
async def delete_package_by_code(package_code: str, db: Session = Depends(get_db),):
    service = PackageService(db)
    return await service.delete_package_by_package_code(package_code)
