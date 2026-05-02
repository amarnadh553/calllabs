# Third-party libraries
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, Query

# internal imports
from calllabs.utils.database import get_db
from calllabs.auth.db_models import UserAuth
from calllabs.auth import get_current_active_user
from calllabs.services.tests.tests import TestService
from calllabs.models.schemas.tests import TestCreate, TestUpdate
from calllabs.auth.dependencies import TESTS_CREATE, TESTS_READ, TESTS_DELETE, TESTS_UPDATE

router = APIRouter(prefix="/tests", tags=["Tests"])

@router.post("/create_test", dependencies=TESTS_CREATE)
async def create_test(request: TestCreate, db: Session = Depends(get_db),current_user: UserAuth = Depends(get_current_active_user)):
    service = TestService(db)
    return await service.create_test(request, current_user)

@router.get("/get_all_tests", dependencies=TESTS_READ)
async def get_tests(page: int = Query(1, ge=1),limit: int = Query(10, ge=1),db: Session = Depends(get_db)):
    service = TestService(db)
    return await service.get_tests(page, limit)

@router.get("/test/{test_code}", dependencies=TESTS_READ)
async def get_test_by_test_code(test_code: str,db: Session = Depends(get_db)):
    service = TestService(db)
    return await service.get_test_by_code(test_code)

@router.put("/test/{test_code}", dependencies=TESTS_UPDATE)
async def update_test_by_test_code(test_code: str,request: TestUpdate,db: Session = Depends(get_db), current_user: UserAuth = Depends(get_current_active_user)):
    service = TestService(db)
    return await service.update_test_by_code(test_code, request, current_user)

@router.delete("/test/{test_code}", dependencies=TESTS_DELETE)
async def delete_test_by_test_code(test_code: str, db: Session = Depends(get_db)):
    service = TestService(db)
    return await service.delete_test_by_code(test_code)
