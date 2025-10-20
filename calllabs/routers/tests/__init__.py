from sqlalchemy.orm import Session
from calllabs.utils.database import get_db
from fastapi import APIRouter, Depends, Query
from calllabs.services.tests.tests import TestService
from calllabs.models.schemas.tests import TestCreate, TestUpdate
from calllabs.auth.role_dependencies import ADMIN_PRIVILEGED, PATIENT_PRIVILEGED, ADMIN_PATIENT_PRIVILEGED


router = APIRouter(prefix="/tests", tags=["Tests"])

@router.post("/create_test", dependencies=ADMIN_PRIVILEGED)
async def create_test(request: TestCreate,db: Session = Depends(get_db)):
    result = TestService(db)
    return await result.create_test(request)

@router.get("/get_all_tests", dependencies=ADMIN_PATIENT_PRIVILEGED)
async def get_tests(page: int = Query(1, ge=1),limit: int = Query(10, ge=1),db: Session = Depends(get_db)):
    result = TestService(db)
    return await result.get_tests(page, limit)

@router.get("/test/{test_code}", dependencies=ADMIN_PRIVILEGED)
async def get_test_by_test_code(test_code: str,db: Session = Depends(get_db)):
    result = TestService(db)
    return await result.get_test_by_code(test_code)

@router.put("/test/{test_code}", dependencies=ADMIN_PRIVILEGED)
async def update_test_by_test_code(test_code: str,request: TestUpdate,db: Session = Depends(get_db)):
    result = TestService(db)
    return await result.update_test_by_code(test_code, request)

@router.delete("/test/{test_code}", dependencies=ADMIN_PRIVILEGED)
async def delete_test_by_test_code(test_code: str,db: Session = Depends(get_db)):
    result = TestService(db)
    return await result.delete_test_by_code(test_code)
