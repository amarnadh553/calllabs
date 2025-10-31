from fastapi import HTTPException
from sqlalchemy.orm import Session
from calllabs.models.tables.categories import Categories
from calllabs.models.schemas.categories import CategoriesCreate, CategoriesUpdate, CategoriesResponse, CategoriesPaginatedResponse
from calllabs.utils import generic_output_formatter
from calllabs.utils.messages.categories_messages import CategoryMessages
from calllabs.models.tables.tests import Test
from calllabs.models.schemas.tests import TestResponse
from calllabs.exceptions import NotFoundException

class CategoryService:
    def __init__(self, db: Session):
        self.db = db

    @generic_output_formatter(failed_message=CategoryMessages.FAILED_CREATE_CATEGORY, message=CategoryMessages.CATEGORY_CREATED)
    async def create_category(self, request: CategoriesCreate):

        existing_ctg = self.db.query(Categories).filter(Categories.category_code == request.category_code).first()
        child_tests_from_request = request.child_tests or []
        child_tests_str = ",".join(child_tests_from_request)

        # If category exists, update it
        if existing_ctg:
            for field, value in request.dict(exclude_unset=True).items():
                if field == "child_tests":
                    setattr(existing_ctg, "child_tests", child_tests_str)
                else:
                    setattr(existing_ctg, field, value)

            self.db.commit()
            self.db.refresh(existing_ctg)
            ctg = existing_ctg
        else:
            # Create a new category
            new_ctg = Categories(**request.dict(exclude={"child_tests"}),child_tests=child_tests_str)
            self.db.add(new_ctg)
            self.db.commit()
            self.db.refresh(new_ctg)
            ctg = new_ctg

        # Fetch child tests using test_code
        child_test_codes = ctg.child_tests.split(",") if ctg.child_tests else []
        tests = self.db.query(Test).filter(Test.test_code.in_(child_test_codes)).all()
        child_tests_objects = [TestResponse.model_validate(t) for t in tests]

        # Calculate totals
        addition_of_all_striked_prices = sum(t.test_striked_price for t in tests if t.test_striked_price)
        addition_of_all_final_price = sum(t.final_price for t in tests if t.final_price)

        ctg_dict = {**ctg.__dict__,"child_tests": child_tests_objects,"addition_of_all_striked_prices": addition_of_all_striked_prices,"addition_of_all_final_price": addition_of_all_final_price}
        return CategoriesResponse.model_validate(ctg_dict)

    @generic_output_formatter(failed_message=CategoryMessages.FAILED_FETCH_CATEGORIES, message=CategoryMessages.ALL_CATEGORIES_FETCHED)
    async def get_categories(self, page: int = 1, limit: int = 10):

        offset = (page - 1) * limit
        query = self.db.query(Categories).order_by(Categories.created_at.desc())
        total = query.count()

        categories = query.offset(offset).limit(limit).all()
        categories_data = []

        for ctg in categories:
            category_dict = ctg.__dict__.copy()

            # Convert child_tests to list of TestResponse using test codes
            child_test_codes = ctg.child_tests.split(",") if ctg.child_tests else []
            child_tests_objects = []
            addition_of_all_striked_prices = 0
            addition_of_all_final_price = 0

            if child_test_codes:
                tests = self.db.query(Test).filter(Test.test_code.in_(child_test_codes)).all()
                child_tests_objects = [TestResponse.model_validate(t) for t in tests]

                # Calculate totals
                addition_of_all_striked_prices = sum(t.test_striked_price for t in tests if t.test_striked_price)
                addition_of_all_final_price = sum(t.final_price for t in tests if t.final_price)

            category_dict["child_tests"] = child_tests_objects
            category_dict["addition_of_all_striked_prices"] = addition_of_all_striked_prices
            category_dict["addition_of_all_final_price"] = addition_of_all_final_price
            categories_data.append(CategoriesResponse.model_validate(category_dict))

        return CategoriesPaginatedResponse(total=total,page=page,limit=limit,data=categories_data)
    
    @generic_output_formatter(failed_message=CategoryMessages.FAILED_FETCH_CATEGORY, message=CategoryMessages.CATEGORY_FETCHED)
    async def get_category_by_category_code(self, category_code: str):

        ctg = self.db.query(Categories).filter(Categories.category_code == category_code).first()
        if not ctg:
            raise NotFoundException(f"{CategoryMessages.CATEGORY_NOT_FOUND} with {category_code}")

        # Get child tests as full objects using test_code
        child_test_codes = ctg.child_tests.split(",") if ctg.child_tests else []
        tests = self.db.query(Test).filter(Test.test_code.in_(child_test_codes)).all()
        child_tests_objects = [TestResponse.model_validate(t) for t in tests]

        # Calculate totals
        addition_of_all_striked_prices = sum(t.test_striked_price for t in tests if t.test_striked_price)
        addition_of_all_final_price = sum(t.final_price for t in tests if t.final_price)

        ctg_dict = {**ctg.__dict__,"child_tests": child_tests_objects,"addition_of_all_striked_prices": addition_of_all_striked_prices,"addition_of_all_final_price": addition_of_all_final_price}
        return CategoriesResponse.model_validate(ctg_dict)

    @generic_output_formatter(failed_message=CategoryMessages.FAILED_UPDATE_CATEGORY, message=CategoryMessages.CATEGORY_UPDATED)
    async def update_category_by_category_code(self, category_code: str, request: CategoriesUpdate):

        ctg = self.db.query(Categories).filter(Categories.category_code == category_code).first()
        if not ctg:
            raise NotFoundException(CategoryMessages.CATEGORY_NOT_FOUND)

        # Update all fields that are not None
        for field, value in request.dict(exclude_unset=True).items():
            if field == "child_tests":
                setattr(ctg, field, ",".join(value) if value else "")
            else:
                setattr(ctg, field, value)

        self.db.commit()
        self.db.refresh(ctg)

        # Prepare response with child_tests as list using test_code
        child_test_codes = ctg.child_tests.split(",") if ctg.child_tests else []
        tests = self.db.query(Test).filter(Test.test_code.in_(child_test_codes)).all()
        child_tests_objects = [TestResponse.model_validate(t) for t in tests]

        # Calculate totals
        addition_of_all_striked_prices = sum(t.test_striked_price for t in tests if t.test_striked_price)
        addition_of_all_final_price = sum(t.final_price for t in tests if t.final_price)

        ctg_dict = {**ctg.__dict__,"child_tests": child_tests_objects,"addition_of_all_striked_prices": addition_of_all_striked_prices,"addition_of_all_final_price": addition_of_all_final_price}
        return CategoriesResponse.model_validate(ctg_dict)
    
    @generic_output_formatter(failed_message=CategoryMessages.FAILED_DELETE_CATEGORY, message=CategoryMessages.CATEGORY_DELETED)
    async def delete_category_by_category_code(self, category_code: str):

        ctg = self.db.query(Categories).filter(Categories.category_code == category_code).first()
        if not ctg:
            raise NotFoundException(CategoryMessages.CATEGORY_NOT_FOUND)
        self.db.delete(ctg)
        self.db.commit()
        return {"category_code": category_code, "deleted": True}
