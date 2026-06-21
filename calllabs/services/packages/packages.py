from sqlalchemy import text
from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.orm import Session
from calllabs.exceptions import ConflictException, NotFoundException
from calllabs.utils import generic_output_formatter
from calllabs.sql.config.queries import PACKAGE_QUERIES
from calllabs.utils.messages.packages_messages import PackageMessages
from calllabs.models.schemas.packages import PackageCreate, PackagesPaginatedResponse
from calllabs.telemetry import trace_block, trace_calls

class PackageDataProcessor:
    def __init__(self, db):
        self.db = db

    def _fetch_items(self, table: str, codes: list[str], column: str = "category_code"):
        """Generic helper to fetch records dynamically using IN clause"""
        if not codes:
            return []

        placeholders = ", ".join([f":code{i}" for i in range(len(codes))])
        params = {f"code{i}": code for i, code in enumerate(codes)}
        query = text(f"SELECT * FROM metadata.{table} WHERE {column} IN ({placeholders});")
        rows = self.db.execute(query, params).fetchall()
        return [dict(r._mapping) for r in rows]

    def enrich_package(self, package: dict):
        """Attach categories and tests dynamically"""
        if package.get("child_categories"):
            raw_value = package["child_categories"]
            if isinstance(raw_value, list):
                category_codes = [c.strip() for c in raw_value if c.strip()]
            else:
                normalized = (
                    raw_value.replace("{", "")
                    .replace("}", "")
                    .replace("[", "")
                    .replace("]", "")
                    .replace("'", "")
                )
                category_codes = [c.strip() for c in normalized.split(",") if c.strip()]

            package["child_categories"] = self._fetch_items("categories", category_codes)
        else:
            package["child_categories"] = []

        for ctg in package.get("child_categories", []):
            if ctg.get("child_tests"):
                raw_tests = ctg["child_tests"]
                if isinstance(raw_tests, list):
                    test_codes = [t.strip() for t in raw_tests if t.strip()]
                else:
                    normalized_tests = (
                        raw_tests.replace("{", "")
                        .replace("}", "")
                        .replace("[", "")
                        .replace("]", "")
                        .replace("'", "")
                    )
                    test_codes = [t.strip() for t in normalized_tests.split(",") if t.strip()]
                ctg["child_tests"] = self._fetch_items("tests", test_codes, "test_code")
            else:
                ctg["child_tests"] = []

        return package


class PackageService:
    def __init__(self, db: Session):
        self.db = db
        self.processor = PackageDataProcessor(db) 

    # ------------------ Reusable Private Helper Methods ------------------#

    def _fetch_categories_and_tests(self, package: dict):
        """Attach categories and their corresponding tests to a single package."""
        if package.get("child_categories"):
            category_codes = [code.strip() for code in package["child_categories"].split(",") if code.strip()]
            if category_codes:
                placeholders = ", ".join([f":code{i}" for i in range(len(category_codes))])
                params = {f"code{i}": code for i, code in enumerate(category_codes)}
                category_query = text(f"SELECT * FROM metadata.categories WHERE category_code IN ({placeholders});")
                categories = self.db.execute(category_query, params).fetchall()
                package["child_categories"] = [dict(cat._mapping) for cat in categories]
            else:
                package["child_categories"] = []
        else:
            package["child_categories"] = []

        # fetch child tests for each category
        for ctg in package.get("child_categories", []):
            if ctg.get("child_tests"):
                test_codes = [code.strip() for code in ctg["child_tests"].split(",") if code.strip()]
                if test_codes:
                    placeholders = ", ".join([f":code{i}" for i in range(len(test_codes))])
                    params = {f"code{i}": code for i, code in enumerate(test_codes)}
                    test_query = text(f"SELECT * FROM metadata.tests WHERE test_code IN ({placeholders});")
                    tests = self.db.execute(test_query, params).fetchall()
                    ctg["child_tests"] = [dict(test._mapping) for test in tests]
                else:
                    ctg["child_tests"] = []
            else:
                ctg["child_tests"] = []
        return package

    def _transform_package(self, package: dict):
        simplified_pkg = {k: v for k, v in package.items() if k != "child_categories"}
        simplified_pkg["child_categories"] = []

        for ctg in package.get("child_categories", []):
            test_name = [test.get("test_name") for test in ctg.get("child_tests", [])]
            simplified_pkg["child_categories"].append({"category_name": ctg.get("category_name"),"test_name": test_name, "len_of_tests": len(test_name)})
        return simplified_pkg
    
    @trace_calls
    @generic_output_formatter(failed_message=PackageMessages.FAILED_CREATE_PACKAGE, message=PackageMessages.PACKAGE_CREATED)
    async def create_package(self, request: PackageCreate, current_user):
        exists = self.db.execute(text(PACKAGE_QUERIES.get("check_existing")),{"package_code": request.package_code, "package_name": request.package_name}).fetchone()

        if exists:
            conflict_field = "code" if exists.package_code == request.package_code else "name"
            conflict_value = exists.package_code if conflict_field == "code" else exists.package_name
            raise ConflictException(f"Package already exists with {conflict_field}: '{conflict_value}'.")

        created_by = getattr(current_user, "username", "system") or "system"
        data = request.dict(exclude_unset=True)
        data.update({"child_categories": ",".join(request.child_categories or []), "created_by": created_by,"updated_by": created_by})
        result = self.db.execute(text(PACKAGE_QUERIES["create_package"]), data).fetchone()
        self.db.commit()
        return dict(result._mapping)

    @generic_output_formatter(failed_message=PackageMessages.FAILED_FETCH_PACKAGES, message=PackageMessages.ALL_PACKAGES_FETCHED)
    @trace_calls(args=[1, 2])
    async def get_all_packages(self, page: int = 1, limit: int = 10):
        offset = (page - 1) * limit
        with trace_block("db.count_packages", db_system="postgresql", db_table="metadata.packages"):
            total = self.db.execute(text(PACKAGE_QUERIES["count_packages"])).scalar()
        with trace_block("db.fetch_packages_page", page=str(page), limit=str(limit), db_table="metadata.packages"):
            rows = self.db.execute(text(PACKAGE_QUERIES["get_all_packages"]), {"limit": limit, "offset": offset}).fetchall()
        packages = [dict(row._mapping) for row in rows]

        transformed_packages = []
        for pkg in packages:
            pkg = self._fetch_categories_and_tests(pkg)
            transformed_packages.append(self._transform_package(pkg))

        return PackagesPaginatedResponse(total=total, page=page, limit=limit, data=transformed_packages)
    
    @trace_calls(args=[1], kwargs=["package_code"])    # captures package_code on span
    @generic_output_formatter(failed_message=PackageMessages.FAILED_FETCH_PACKAGE, message=PackageMessages.PACKAGE_FETCHED)
    async def get_package_by_code(self, package_code: str):
        query = text(PACKAGE_QUERIES["get_package_by_code"])
        package_row = self.db.execute(query, {"package_code": package_code}).fetchone()

        if not package_row:
            raise NotFoundException(f"Package with code '{package_code}' not found")

        package = dict(package_row._mapping)
        package = self._fetch_categories_and_tests(package)
        transformed_pkg = self._transform_package(package)
        return transformed_pkg

    @generic_output_formatter(failed_message=PackageMessages.FAILED_UPDATE_PACKAGE, message=PackageMessages.PACKAGE_UPDATED)
    @trace_calls(args=[1])
    async def update_package_by_package_code(self, package_code: str, update_data, current_user):
        # Convert Pydantic model to dict (ignore unset fields)
        if hasattr(update_data, "dict"):
            update_data = update_data.dict(exclude_unset=True)

        # Add updated_by and updated_at
        updated_by = getattr(current_user, "username", "system") or "system"
        update_data["updated_by"] = updated_by
        update_data["updated_at"] = datetime.utcnow()

        # Convert lists to comma-separated strings (important!)
        for key, value in update_data.items():
            if isinstance(value, list):
                update_data[key] = ",".join(map(str, value))

        # Prepare dynamic SQL SET clauses
        set_clauses = []
        params = {"package_code": package_code}

        for key, value in update_data.items():
            set_clauses.append(f"{key} = :{key}")
            params[key] = value

        if not set_clauses:
            return {"message": "No fields to update"}

        # Build update query
        update_query = text(f"""UPDATE metadata.packages SET {', '.join(set_clauses)} WHERE package_code = :package_code RETURNING *;""")
        result = self.db.execute(update_query, params).fetchone()
        if not result:
            raise HTTPException(status_code=404, detail=f"Package with code '{package_code}' not found")
        self.db.commit()
        package = dict(result._mapping)
        final_result = self.processor.enrich_package(package)
        return final_result
    
    @trace_calls(args=[1])
    @generic_output_formatter(failed_message=PackageMessages.FAILED_DELETE_PACKAGE, message=PackageMessages.PACKAGE_DELETED)
    async def delete_package_by_package_code(self, package_code: str):
        result = self.db.execute(text(PACKAGE_QUERIES["delete_package_by_code"]), {"package_code": package_code}).fetchone()
        if not result:
            raise NotFoundException(f"Package with code '{package_code}' not found")
        self.db.commit()
        return dict(result._mapping)