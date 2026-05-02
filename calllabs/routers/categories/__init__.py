# Third-party libraries
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

# internal imports
from calllabs.utils.database import get_db
from calllabs.auth.db_models import UserAuth
from calllabs.auth import get_current_active_user
from calllabs.services.categories.categories import CategoryService
from calllabs.models.schemas.categories import CategoriesCreate, CategoriesUpdate
from calllabs.auth.dependencies import ADMIN_PRIVILEGED, ADMIN_PATIENT_PRIVILEGED
from calllabs.auth.dependencies import CATEGORIES_CREATE, CATEGORIES_READ, CATEGORIES_UPDATE, CATEGORIES_DELETE

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.post("/create_category", dependencies=CATEGORIES_CREATE)
async def create_category(request: CategoriesCreate, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = CategoryService(db)
    return await service.create_category(request, current_user)

@router.get("/get_all_categories", dependencies=CATEGORIES_READ)
async def get_categories(page: int = Query(1, ge=1), limit: int = Query(10, ge=1), db: Session = Depends(get_db)):
    service = CategoryService(db)
    return await service.get_categories(page, limit)

@router.get("/category/{category_code}", dependencies=CATEGORIES_READ)
async def get_category_by_code(category_code: str, db: Session = Depends(get_db)):
    service = CategoryService(db)
    return await service.get_category_by_category_code(category_code)

@router.put("/category/{category_code}", dependencies=CATEGORIES_UPDATE)
async def update_category_by_code(category_code: str, request: CategoriesUpdate, db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = CategoryService(db)
    return await service.update_category_by_category_code(category_code, request, current_user)

@router.delete("/category/{category_code}", dependencies=CATEGORIES_DELETE)
async def delete_category_by_code(category_code: str, db: Session = Depends(get_db)):
    service = CategoryService(db)
    return await service.delete_category_by_category_code(category_code)
