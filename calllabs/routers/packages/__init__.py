from sqlalchemy.orm import Session
from calllabs.utils.database import get_db
from calllabs.auth.dependencies import ADMIN
from fastapi import APIRouter, Depends, Query
from calllabs.models.schemas.packages import PackageUpdate
from calllabs.services.packages.packages import PackageCreate, PackageService
from calllabs.auth.role_dependencies import ADMIN_PRIVILEGED, PATIENT_PRIVILEGED, ADMIN_PATIENT_PRIVILEGED

router = APIRouter(prefix="/packages", tags=["Packages"])

@router.post("/create_package", dependencies=ADMIN_PRIVILEGED)
async def create_package(request: PackageCreate, db: Session = Depends(get_db)):
    service = PackageService(db)
    return await service.create_package(request)

@router.get("/get_all_packages", dependencies=ADMIN_PATIENT_PRIVILEGED)
async def get_packages(page: int = Query(1, ge=1), limit: int = Query(10, ge=1), db: Session = Depends(get_db)):
    service = PackageService(db)
    return await service.get_packages(page, limit)

@router.get("/get_package_by_code/{package_code}", dependencies=ADMIN_PRIVILEGED)
async def get_package_by_package_code(package_code: str, db: Session = Depends(get_db)):
    service = PackageService(db)
    return await service.get_package_by_package_code(package_code)

@router.put("/update_package_by_code/{package_code}", dependencies=ADMIN_PRIVILEGED)
async def update_package_by_package_code(package_code: str, request: PackageUpdate, db: Session = Depends(get_db)):
    service = PackageService(db)
    return await service.update_package_by_package_code(package_code, request)

@router.delete("/delete_package_by_code/{package_code}", dependencies=ADMIN_PRIVILEGED)
async def delete_package_by_package_code(package_code: str, db: Session = Depends(get_db)):
    service = PackageService(db)
    return await service.delete_package_by_package_code(package_code)