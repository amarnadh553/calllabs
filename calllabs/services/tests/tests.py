from datetime import datetime
from sqlalchemy.orm import Session
from calllabs.models.tables.tests import Test
from calllabs.utils.utilities import get_uuid
from calllabs.utils import generic_output_formatter
from calllabs.utils.messages.test_messages import TestMessages
from calllabs.models.schemas.tests import TestCreate, TestUpdate, TestResponse, PaginatedResponse
from fastapi import HTTPException


class TestService:
    def __init__(self, db: Session):
        self.db = db

    @generic_output_formatter(failed_message=TestMessages.FAILED_GET_TESTS, message=TestMessages.TEST_FETCHED)
    async def get_tests(self, page: int = 1, limit: int = 10):
        offset = (page - 1) * limit
        query = self.db.query(Test).order_by(Test.created_at.desc())
        total = query.count()
        tests = query.offset(offset).limit(limit).all()
        test_data = [TestResponse.model_validate(test) for test in tests]
        return PaginatedResponse[TestResponse](total=total,page=page, limit=limit, data=test_data)

    @generic_output_formatter(failed_message="Failed to create test", message=TestMessages.TEST_CREATED)
    async def create_test(self, request: TestCreate):
        # Check if test exists with the same code AND name
        existing_test = (self.db.query(Test).filter((Test.test_code == request.test_code) | (Test.test_name == request.test_name)).first())

        if existing_test:
            conflict_field = ("code" if existing_test.test_code == request.test_code else "name")
            conflict_value = (existing_test.test_code if conflict_field == "code" else existing_test.test_name)
            raise HTTPException(status_code=409, detail=f"Test already exists with {conflict_field}: '{conflict_value}'.")

        # Create new test
        new_test = Test(**request.dict())
        self.db.add(new_test)
        self.db.commit()
        self.db.refresh(new_test)

        return TestResponse.model_validate(new_test)

    @generic_output_formatter(failed_message=TestMessages.TEST_NOT_FOUND, message=TestMessages.TEST_FETCHED)
    async def get_test_by_code(self, test_code: str):
        test = self.db.query(Test).filter(Test.test_code == test_code).first()
        if not test:
            raise Exception(TestMessages.TEST_NOT_FOUND)
        return TestResponse.model_validate(test)

    @generic_output_formatter(failed_message="Failed to update test", message=TestMessages.TEST_UPDATED)
    async def update_test_by_code(self, test_code: str, request: TestUpdate):
        test = self.db.query(Test).filter(Test.test_code == test_code).first()
        if not test:
            raise Exception(TestMessages.TEST_NOT_FOUND)
        for field, value in request.dict(exclude_unset=True).items():
            setattr(test, field, value)
        test.updated_at = datetime.utcnow()
        self.db.commit()
        return TestResponse.model_validate(test)

    @generic_output_formatter(failed_message="Failed to delete test", message=TestMessages.TEST_DELETED)
    async def delete_test_by_code(self, test_code: str):
        test = self.db.query(Test).filter(Test.test_code == test_code).first()
        if not test:
            raise Exception(TestMessages.TEST_NOT_FOUND)
        self.db.delete(test)
        self.db.commit()
        return TestResponse.model_validate(test)
