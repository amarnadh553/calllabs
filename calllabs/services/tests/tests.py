from sqlalchemy import text
from sqlalchemy.orm import Session
from fastapi import HTTPException
from calllabs.models.schemas.tests import TestCreate, TestUpdate, TestResponse, PaginatedResponse
from calllabs.utils import generic_output_formatter
from calllabs.utils.messages.test_messages import TestMessages
from calllabs.sql.config.queries import TEST_QUERIES
from calllabs.exceptions import ConflictException
from calllabs.auth.models import UserRoles
from datetime import datetime
from calllabs.telemetry import trace_calls



class TestService:
    
    def __init__(self, db: Session):
        self.db = db

    @generic_output_formatter(failed_message=TestMessages.FAILED_GET_TESTS, message=TestMessages.TEST_FETCHED)
    @trace_calls(args=[1, 2])
    async def get_tests(self, page: int = 1, limit: int = 10):
        offset = (page - 1) * limit
        total = self.db.execute(text(TEST_QUERIES["count_tests"])).scalar()
        query = text(TEST_QUERIES.get("get_tests"))
        rows = self.db.execute(query, {"limit": limit, "offset": offset}).fetchall()
        tests = [dict(row._mapping) for row in rows]
        return PaginatedResponse[TestResponse](total=total, page=page, limit=limit, data=tests)

    @generic_output_formatter(failed_message=TestMessages.FAILED_CREATE_TEST,message=TestMessages.TEST_CREATED)
    @trace_calls
    async def create_test(self, request: TestCreate, current_user):
        exists = self.db.execute(text(TEST_QUERIES.get("check_existing")), {"test_code": request.test_code, "test_name": request.test_name}).fetchone()
        if exists:
            conflict_field = "code" if exists.test_code == request.test_code else "name"
            conflict_value = exists.test_code if conflict_field == "code" else exists.test_name
            raise ConflictException(f"Test already exists with {conflict_field}: '{conflict_value}'.")
        created_by = getattr(current_user, "username", "system") or "system"
        updated_by = created_by
        data = request.dict(exclude_unset=True)
        data.update({"created_by": created_by,"updated_by": updated_by})
        result = self.db.execute(text(TEST_QUERIES["create_test"]), data).fetchone()
        self.db.commit()
        return dict(result._mapping)
    
    @generic_output_formatter(failed_message=TestMessages.TEST_NOT_FOUND,message=TestMessages.TEST_FETCHED)
    @trace_calls(args=[1])
    async def get_test_by_code(self, test_code: str):
        result = self.db.execute(text(TEST_QUERIES.get("get_test_by_code")),{"test_code": test_code}).fetchone()
        if not result:
            raise Exception(TestMessages.TEST_NOT_FOUND)
        return dict(result._mapping)
    
    @generic_output_formatter(failed_message=TestMessages.FAILED_UPDATE_TEST,message=TestMessages.TEST_UPDATED)
    @trace_calls(args=[1])
    async def update_test_by_code(self, test_code: str, request: TestUpdate, current_user):
        query = text(TEST_QUERIES.get("update_test_by_code"))
        username = current_user.username
        role = current_user.role
        updated_by = username if role in [UserRoles.admin.value, UserRoles.superadmin.value] else f"patient_{username}"
        params = {"test_code": test_code, "updated_by": updated_by, **request.model_dump()}
        result = self.db.execute(query, params).fetchone()
        if not result:
            raise Exception(TestMessages.TEST_NOT_FOUND)
        self.db.commit()
        return dict(result._mapping)

    @generic_output_formatter(failed_message=TestMessages.FAILED_DELETE_TEST, message=TestMessages.TEST_DELETED)
    @trace_calls(args=[1])
    async def delete_test_by_code(self, test_code: str):
        result = self.db.execute(text(TEST_QUERIES.get("delete_test_by_code")), {"test_code": test_code}).fetchone()
        if not result:
            raise Exception(TestMessages.TEST_NOT_FOUND)
        self.db.commit()
        return dict(result._mapping)
