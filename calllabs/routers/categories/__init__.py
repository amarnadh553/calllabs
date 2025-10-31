from sqlalchemy.orm import Session
from calllabs.utils.database import get_db
from calllabs.auth.dependencies import ADMIN
from fastapi import APIRouter, Depends, Query
from calllabs.models.schemas.categories import CategoriesUpdate
from calllabs.services.categories.categories import CategoriesCreate, CategoryService
from calllabs.auth.role_dependencies import ADMIN_PRIVILEGED, PATIENT_PRIVILEGED, ADMIN_PATIENT_PRIVILEGED

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.post("/create_category", dependencies=ADMIN_PRIVILEGED)
async def create_category(request: CategoriesCreate, db: Session = Depends(get_db)):
    service = CategoryService(db)
    return await service.create_category(request)

@router.get("/get_all_categories", dependencies=ADMIN_PATIENT_PRIVILEGED)
async def get_categories(page: int = Query(1, ge=1), limit: int = Query(10, ge=1), db: Session = Depends(get_db)):
    service = CategoryService(db)
    return await service.get_categories(page, limit)

@router.get("/get_category_by_code/{category_code}", dependencies=ADMIN_PRIVILEGED)
async def get_category_by_category_code(category_code: str, db: Session = Depends(get_db)):
    service = CategoryService(db)
    return await service.get_category_by_category_code(category_code)

@router.put("/update_category_by_code/{category_code}", dependencies=ADMIN_PRIVILEGED)
async def update_category_by_category_code(category_code: str, request: CategoriesUpdate, db: Session = Depends(get_db)):
    service = CategoryService(db)
    return await service.update_category_by_category_code(category_code, request)

@router.delete("/delete_category_by_code/{category_code}", dependencies=ADMIN_PRIVILEGED)
async def delete_category_by_category_code(category_code: str, db: Session = Depends(get_db)):
    service = CategoryService(db)
    return await service.delete_category_by_category_code(category_code)