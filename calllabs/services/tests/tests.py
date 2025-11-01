from sqlalchemy import text
from sqlalchemy.orm import Session
from fastapi import HTTPException
from calllabs.models.schemas.tests import TestCreate, TestUpdate, TestResponse, PaginatedResponse
from calllabs.utils import generic_output_formatter
from calllabs.utils.messages.test_messages import TestMessages
from calllabs.sql.config.queries import TEST_QUERIES
from calllabs.exceptions import ConflictException


class TestService:
    def __init__(self, db: Session):
        self.db = db

    @generic_output_formatter(failed_message=TestMessages.FAILED_GET_TESTS, message=TestMessages.TEST_FETCHED)
    async def get_tests(self, page: int = 1, limit: int = 10):
        offset = (page - 1) * limit
        total = self.db.execute(text(TEST_QUERIES["count_tests"])).scalar()
        query = text(TEST_QUERIES.get("get_tests"))
        rows = self.db.execute(query, {"limit": limit, "offset": offset}).fetchall()
        tests = [dict(row._mapping) for row in rows]
        return PaginatedResponse[TestResponse](total=total, page=page, limit=limit, data=tests)

    @generic_output_formatter(failed_message="Failed to create test", message=TestMessages.TEST_CREATED)
    async def create_test(self, request: TestCreate):
        exists = self.db.execute(text(TEST_QUERIES.get("check_existing")), {"test_code": request.test_code, "test_name": request.test_name}).fetchone()
        if exists:
            conflict_field = "code" if exists.test_code == request.test_code else "name"
            conflict_value = exists.test_code if conflict_field == "code" else exists.test_name
            raise ConflictException(f"Test already exists with {conflict_field}: '{conflict_value}'.")
        params = request.model_dump()
        params["updated_by"] = getattr(request, "updated_by", "system")
        query = text(TEST_QUERIES["create_test"])
        new_test = self.db.execute(query, params).fetchone()
        self.db.commit()
        return dict(new_test._mapping)

    @generic_output_formatter(failed_message=TestMessages.TEST_NOT_FOUND, message=TestMessages.TEST_FETCHED)
    async def get_test_by_code(self, test_code: str):
        result = self.db.execute(text(TEST_QUERIES.get("get_test_by_code")), {"test_code": test_code}).fetchone()
        if not result:
            raise Exception(TestMessages.TEST_NOT_FOUND)
        return dict(result._mapping)

    @generic_output_formatter(failed_message="Failed to update test", message=TestMessages.TEST_UPDATED)
    async def update_test_by_code(self, test_code: str, request: TestUpdate, updated_by: str = "system"):
        query = text(TEST_QUERIES.get("update_test_by_code"))
        params = {"test_code": test_code, "updated_by": updated_by, **request.model_dump()}
        result = self.db.execute(query, params).fetchone()
        if not result:
            raise Exception(TestMessages.TEST_NOT_FOUND)
        self.db.commit()
        return dict(result._mapping)

    @generic_output_formatter(failed_message="Failed to delete test", message=TestMessages.TEST_DELETED)
    async def delete_test_by_code(self, test_code: str):
        result = self.db.execute(text(TEST_QUERIES.get("delete_test_by_code")), {"test_code": test_code}).fetchone()
        if not result:
            raise Exception(TestMessages.TEST_NOT_FOUND)
        self.db.commit()
        return dict(result._mapping)
