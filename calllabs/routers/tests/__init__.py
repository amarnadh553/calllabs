from typing import Annotated
from sqlalchemy.orm import Session
from calllabs.utils.database import get_db
from fastapi import APIRouter, Depends, Query
from calllabs.services.tests.tests import TestService
from calllabs.models.schemas.tests import TestCreate, TestUpdate
from calllabs.auth import RoleChecker
from calllabs.auth.dependencies import ADMIN

router = APIRouter(prefix="/tests", tags=["Tests"])

@router.post("/test", dependencies=ADMIN)
async def create_test(request: TestCreate,db: Session = Depends(get_db)):
    result = TestService(db)
    return await result.create_test(request)

@router.get("/test", dependencies=ADMIN)
async def get_tests(page: int = Query(1, ge=1),limit: int = Query(10, ge=1),db: Session = Depends(get_db)):
    result = TestService(db)
    return await result.get_tests(page, limit)

@router.get("/test/{test_uid}", dependencies=ADMIN)
async def get_test_by_id(test_uid: str,db: Session = Depends(get_db)):
    result = TestService(db)
    return await result.get_test_by_uid(test_uid)

@router.put("/test/{test_uid}", dependencies=ADMIN)
async def update_test_by_id(test_uid: str,request: TestUpdate,db: Session = Depends(get_db)):
    result = TestService(db)
    return await result.update_test(test_uid, request)

@router.delete("/test/{test_uid}", dependencies=ADMIN)
async def delete_test_by_id(test_uid: str,db: Session = Depends(get_db)):
    result = TestService(db)
    return await result.delete_test(test_uid)
