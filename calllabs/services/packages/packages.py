from fastapi import HTTPException
from sqlalchemy.orm import Session
from calllabs.models.tables.packages import Package
from calllabs.models.schemas.packages import PackageCreate, PackageUpdate, PackageResponse, PackagePaginatedResponse
from calllabs.utils import generic_output_formatter
from calllabs.utils.messages.package_messages import PackageMessages
from calllabs.models.tables.tests import Test
from calllabs.models.schemas.tests import TestResponse

class PackageService:
    def __init__(self, db: Session):
        self.db = db

    @generic_output_formatter(failed_message="Failed to create package", message=PackageMessages.PACKAGE_CREATED)
    async def create_package(self, request: PackageCreate):
        # Check if package exists by code or name
        existing_pkg = (self.db.query(Package).filter((Package.package_code == request.package_code) | (Package.package_name == request.package_name)).first())
        if existing_pkg:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"Package already exists with "
                    f"{'code' if existing_pkg.package_code == request.package_code else 'name'}: "
                    f"{existing_pkg.package_code if existing_pkg.package_code == request.package_code else existing_pkg.package_name}"
                ),
            )

        # Create new package
        child_tests_from_request = request.child_tests or []
        new_pkg = Package(
            **request.dict(exclude={"child_tests"}),
            child_tests=",".join(child_tests_from_request)
        )
        self.db.add(new_pkg)
        self.db.commit()
        self.db.refresh(new_pkg)

        # Convert child_tests to TestResponse objects
        child_test_ids = new_pkg.child_tests.split(",") if new_pkg.child_tests else []
        child_tests_objects = []
        if child_test_ids:
            tests = self.db.query(Test).filter(Test.test_uid.in_(child_test_ids)).all()
            child_tests_objects = [TestResponse.model_validate(t) for t in tests]

        response_data = PackageResponse.model_validate({
            **new_pkg.__dict__,
            "child_tests": child_tests_objects
        })
        return response_data

    @generic_output_formatter(failed_message="Failed to fetch packages", message=PackageMessages.PACKAGE_FETCHED)
    async def get_packages(self, page: int = 1, limit: int = 10):
        offset = (page - 1) * limit
        query = self.db.query(Package).order_by(Package.created_at.desc())
        total = query.count()

        packages = query.offset(offset).limit(limit).all()
        package_data = []

        for pkg in packages:
            package_dict = pkg.__dict__.copy()

            # Convert child_tests to list of TestResponse
            child_test_ids = pkg.child_tests.split(",") if pkg.child_tests else []
            child_tests_objects = []
            addition_of_all_striked_prices = 0
            addition_of_all_final_price = 0
            if child_test_ids:
                tests = self.db.query(Test).filter(Test.test_uid.in_(child_test_ids)).all()
                child_tests_objects = [TestResponse.model_validate(t) for t in tests]

                # Calculate totals
                addition_of_all_striked_prices = sum(t.test_striked_price for t in tests if t.test_striked_price)
                addition_of_all_final_price = sum(t.final_price for t in tests if t.final_price)

            package_dict["child_tests"] = child_tests_objects
            package_dict["addition_of_all_striked_prices"] = addition_of_all_striked_prices
            package_dict["addition_of_all_final_price"] = addition_of_all_final_price
            package_data.append(PackageResponse.model_validate(package_dict))

        return PackagePaginatedResponse(
            total=total,
            page=page,
            limit=limit,
            data=package_data
        )
    
    @generic_output_formatter(failed_message="Failed to fetch package", message=PackageMessages.PACKAGE_FETCHED)
    async def get_package_by_package_code(self, package_code: str):
        pkg = self.db.query(Package).filter(Package.package_code == package_code).first()
        if not pkg:
            raise HTTPException(status_code=404, detail=f"Package not found with {package_code}")

        # Get child tests as full objects
        child_test_ids = pkg.child_tests.split(",") if pkg.child_tests else []
        tests = self.db.query(Test).filter(Test.test_uid.in_(child_test_ids)).all()
        child_tests_objects = [TestResponse.model_validate(t) for t in tests]

        # Calculate totals
        addition_of_all_striked_prices = sum(t.test_striked_price for t in tests if t.test_striked_price)
        addition_of_all_final_price = sum(t.final_price for t in tests if t.final_price)

        pkg_dict = {**pkg.__dict__, "child_tests": child_tests_objects, "addition_of_all_striked_prices": addition_of_all_striked_prices, "addition_of_all_final_price": addition_of_all_final_price}
        return PackageResponse.model_validate(pkg_dict)

    @generic_output_formatter(failed_message="Failed to update package", message=PackageMessages.PACKAGE_UPDATED)
    async def update_package_by_package_code(self, package_code: str, request: PackageUpdate):
        pkg = self.db.query(Package).filter(Package.package_code == package_code).first()
        if not pkg:
            raise HTTPException(status_code=404, detail="Package not found")

        # Update all fields that are not None
        for field, value in request.dict(exclude_unset=True).items():
            if field == "child_tests":
                # Convert list to comma-separated string
                setattr(pkg, field, ",".join(value) if value else "")
            else:
                setattr(pkg, field, value)

        self.db.commit()
        self.db.refresh(pkg)

        # Prepare response with child_tests as list
        child_test_ids = pkg.child_tests.split(",") if pkg.child_tests else []
        tests = self.db.query(Test).filter(Test.test_uid.in_(child_test_ids)).all()
        child_tests_objects = [TestResponse.model_validate(t) for t in tests]

        pkg_dict = {**pkg.__dict__, "child_tests": child_tests_objects}
        return PackageResponse.model_validate(pkg_dict)
    
    @generic_output_formatter(failed_message="Failed to delete package", message=PackageMessages.PACKAGE_DELETED)
    async def delete_package_by_package_code(self, package_code: str):
        pkg = self.db.query(Package).filter(Package.package_code == package_code).first()
        if not pkg:
            raise HTTPException(status_code=404, detail="Package not found")

        self.db.delete(pkg)
        self.db.commit()
        return {"package_code": package_code, "deleted": True}
