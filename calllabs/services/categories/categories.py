from sqlalchemy import text
from sqlalchemy.orm import Session
from fastapi import HTTPException
from calllabs.models.schemas.categories import CategoriesCreate, CategoriesUpdate, CategoriesResponse, CategoriesPaginatedResponse
from calllabs.utils import generic_output_formatter
from calllabs.utils.messages.categories_messages import CategoryMessages
from calllabs.sql.config.queries import CATEGORIES_QUERIES, TEST_QUERIES
from calllabs.exceptions import ConflictException, NotFoundException
from calllabs.models.schemas.tests import TestResponse
from calllabs.auth.models import UserRoles
from datetime import datetime
from calllabs.telemetry import trace_calls

class CategoryService:
    def __init__(self, db: Session):
        self.db = db

    @generic_output_formatter(failed_message=CategoryMessages.FAILED_CREATE_CATEGORY, message=CategoryMessages.CATEGORY_CREATED)
    @trace_calls
    async def create_category(self, request: CategoriesCreate, current_user):
        exists = self.db.execute(text(CATEGORIES_QUERIES.get("check_existing")), {"category_code": request.category_code, "category_name": request.category_name}).fetchone()
        if exists:
            conflict_field = "code" if exists.category_code == request.category_code else "name"
            conflict_value = exists.category_code if conflict_field == "code" else exists.category_name
            raise ConflictException(f"Category already exists with {conflict_field}: '{conflict_value}'.")

        created_by = getattr(current_user, "username", "system") or "system"
        updated_by = created_by
        data = request.dict(exclude_unset=True)
        data.update({"child_tests": ",".join(request.child_tests or []), "created_by": created_by,"updated_by": updated_by})
        result = self.db.execute(text(CATEGORIES_QUERIES["create_category"]), data).fetchone()
        self.db.commit()
        return dict(result._mapping)

    @generic_output_formatter(failed_message=CategoryMessages.FAILED_FETCH_CATEGORIES, message=CategoryMessages.ALL_CATEGORIES_FETCHED)
    @trace_calls(args=[1, 2])
    async def get_categories(self, page: int = 1, limit: int = 10):
        offset = (page - 1) * limit
        total = self.db.execute(text(CATEGORIES_QUERIES["count_categories"])).scalar()
        rows = self.db.execute(text(CATEGORIES_QUERIES["get_all_categories"]),{"limit": limit, "offset": offset}).fetchall()
        categories = [dict(row._mapping) for row in rows]
        all_tests = self.db.execute(text(TEST_QUERIES["get_tests"]), {"limit": 999999, "offset": 0}).fetchall()
        all_tests = [dict(row._mapping) for row in all_tests]
        for category in categories:
            child_tests_codes = category.get("child_tests", "").split(",") if category.get("child_tests") else []
            if child_tests_codes:
                category_tests = [t for t in all_tests if t["test_code"] in child_tests_codes]
                category["child_tests"] = category_tests
                category["addition_of_all_striked_prices"] = sum(t["test_striked_price"] for t in category_tests)
                category["addition_of_all_final_price"] = sum(t["final_price"] for t in category_tests)
            else:
                category["child_tests"] = []
                category["addition_of_all_striked_prices"] = 0
                category["addition_of_all_final_price"] = 0
        return CategoriesPaginatedResponse(total=total, page=page, limit=limit, data=categories)

    @generic_output_formatter(failed_message=CategoryMessages.FAILED_FETCH_CATEGORY, message=CategoryMessages.CATEGORY_FETCHED)
    @trace_calls(args=[1])
    async def get_category_by_category_code(self, category_code: str):
        result = self.db.execute(text(CATEGORIES_QUERIES.get("get_category_by_code")),{"category_code": category_code}).fetchone()
        if not result:
            raise NotFoundException(CategoryMessages.CATEGORY_NOT_FOUND)
        category = dict(result._mapping)
        child_tests_codes = category.get("child_tests", "").split(",") if category.get("child_tests") else []
        if child_tests_codes:
            tests = self.db.execute(text(TEST_QUERIES["get_tests"]), {"limit": 9999999, "offset": 0}).fetchall()
            all_tests = [dict(row._mapping) for row in tests]
            category["child_tests"] = [t for t in all_tests if t["test_code"] in child_tests_codes]
        return category

    @generic_output_formatter(failed_message=CategoryMessages.FAILED_UPDATE_CATEGORY, message=CategoryMessages.CATEGORY_UPDATED)
    @trace_calls(args=[1])
    async def update_category_by_category_code(self, category_code: str, request: CategoriesUpdate, current_user):
        username = current_user.username
        role = current_user.role
        updated_by = username if role in [UserRoles.admin.value, UserRoles.superadmin.value] else f"patient_{username}"
        data = request.dict(exclude_unset=True)
        data["child_tests"] = ",".join(request.child_tests) if request.child_tests else None
        data.update({"category_code": category_code, "updated_by": updated_by})
        result = self.db.execute(text(CATEGORIES_QUERIES["update_category_by_code"]), data).fetchone()
        if not result:
            raise NotFoundException(CategoryMessages.CATEGORY_NOT_FOUND)
        self.db.commit()
        return dict(result._mapping)

    @generic_output_formatter(failed_message=CategoryMessages.FAILED_DELETE_CATEGORY, message=CategoryMessages.CATEGORY_DELETED)
    @trace_calls(args=[1])
    async def delete_category_by_category_code(self, category_code: str):
        result = self.db.execute(text(CATEGORIES_QUERIES["delete_category_by_code"]), {"category_code": category_code}).fetchone()
        if not result:
            raise NotFoundException(CategoryMessages.CATEGORY_NOT_FOUND)
        self.db.commit()
        return dict(result._mapping)
