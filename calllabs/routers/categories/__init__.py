from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from calllabs.utils.database import get_db
from calllabs.services.categories.categories import CategoryService
from calllabs.models.schemas.categories import CategoriesCreate, CategoriesUpdate
from calllabs.auth.role_dependencies import ADMIN_PRIVILEGED, ADMIN_PATIENT_PRIVILEGED
from calllabs.auth.db_models import UserAuth
from calllabs.auth import get_current_active_user
from calllabs.utils.utilities import measure_latency

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.post("/create_category", dependencies=ADMIN_PRIVILEGED)
async def create_category(request: CategoriesCreate, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = CategoryService(db)
    return await service.create_category(request, current_user)

@router.get("/get_all_categories", dependencies=ADMIN_PATIENT_PRIVILEGED)
async def get_categories(page: int = Query(1, ge=1), limit: int = Query(10, ge=1), db: Session = Depends(get_db)):
    service = CategoryService(db)
    return await service.get_categories(page, limit)

@router.get("/category/{category_code}", dependencies=ADMIN_PATIENT_PRIVILEGED)
async def get_category_by_code(category_code: str, db: Session = Depends(get_db)):
    service = CategoryService(db)
    return await service.get_category_by_category_code(category_code)

@router.put("/category/{category_code}", dependencies=ADMIN_PRIVILEGED)
async def update_category_by_code(category_code: str, request: CategoriesUpdate, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = CategoryService(db)
    return await service.update_category_by_category_code(category_code, request, current_user)

@router.delete("/category/{category_code}", dependencies=ADMIN_PRIVILEGED)
async def delete_category_by_code(category_code: str, db: Session = Depends(get_db)):
    service = CategoryService(db)
    return await service.delete_category_by_category_code(category_code)
