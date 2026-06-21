import json
from sqlalchemy import text
from fastapi import HTTPException
from calllabs.sql.config.queries import CART_QUERIES
from calllabs.utils import generic_output_formatter
from calllabs.utils.utilities import get_json_serializable
from calllabs.telemetry import trace_calls


class CartService:
    def __init__(self, db):
        self.db = db

    @generic_output_formatter(failed_message="Failed to add items to cart", message="Item's added to cart successfully")
    @trace_calls(args=[1])
    async def add_to_cart(self, username: str, data: dict):
        try:
            payload = {
                "username": username,
                # "test_codes": get_json_serializable(data.get("test_codes", [])),
                # "category_codes": get_json_serializable(data.get("category_codes", [])),
                # "package_codes": get_json_serializable(data.get("package_codes", [])),
                "test_codes": json.dumps(data.get("test_codes", [])),
                "category_codes": json.dumps(data.get("category_codes", [])),
                "package_codes": json.dumps(data.get("package_codes", [])),
                "created_by": username,
                "updated_by": username,
            }

            result = self.db.execute(text(CART_QUERIES["insert_or_update_cart"]), payload).mappings().fetchone()
            print("Raw result from DB:", result)
            keys_to_include = ['username', "test_codes", "category_codes", "package_codes"]
            result = {key: value for key, value in dict(result).items() if key in keys_to_include}

            self.db.commit()
            return result

        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
        

    @generic_output_formatter(failed_message="Failed to update cart", message="Cart updated successfully")
    @trace_calls(args=[1])
    async def update_cart(self, username: str, data: dict):
        try:
            payload = {
                "username": username,
                "test_codes": json.dumps(data.get("test_codes", [])),
                "category_codes": json.dumps(data.get("category_codes", [])),
                "package_codes": json.dumps(data.get("package_codes", [])),
                "updated_by": username,
            }

            query = """
                UPDATE metadata.cart
                SET 
                    test_codes = CAST(:test_codes AS jsonb),
                    category_codes = CAST(:category_codes AS jsonb),
                    package_codes = CAST(:package_codes AS jsonb),
                    updated_by = :updated_by,
                    updated_at = CURRENT_TIMESTAMP
                WHERE username = :username
                RETURNING *;
            """

            result = self.db.execute(text(query), payload).mappings().fetchone()
            self.db.commit()
            if not result:
                raise HTTPException(status_code=404, detail="Cart not found")
            return result

        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))

    @generic_output_formatter(failed_message="Failed to fetch cart", message="Cart fetched successfully")
    @trace_calls(args=[1])
    async def get_cart(self, username: str):
        try:
            result = self.db.execute(text(CART_QUERIES["get_cart_with_user"]), {"username": username}).mappings().fetchone()
            if not result:
                return {"message": "No items in cart", "data": []}
            result = {k: v for k, v in result.items() if not (isinstance(v, list) and not v)}
            return dict(result)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @generic_output_formatter(failed_message="Failed to delete item from cart", message="Item deleted from cart successfully")
    @trace_calls(args=[1, 2])
    async def delete_specific_item(self, username: str, code: str):
        try:
            # Fetch current cart
            query = text("SELECT * FROM metadata.cart WHERE username = :username")
            cart = self.db.execute(query, {"username": username}).mappings().fetchone()
            print("Current cart:", cart)
            if not cart:
                raise HTTPException(status_code=404, detail="Cart not found")

            # PostgreSQL JSONB → already Python lists
            test_codes = cart["test_codes"] or []
            category_codes = cart["category_codes"] or []
            package_codes = cart["package_codes"] or []

            found = False
            removed_from = None

            if code in test_codes:
                test_codes.remove(code)
                found = True
                removed_from = "test"

            elif code in category_codes:
                category_codes.remove(code)
                found = True
                removed_from = "category"

            elif code in package_codes:
                package_codes.remove(code)
                found = True
                removed_from = "package"

            if not found:
                raise HTTPException(status_code=404, detail=f"Code '{code}' not found in cart")

            update_query = text("""
                UPDATE metadata.cart
                SET 
                    test_codes = CAST(:test_codes AS jsonb),
                    category_codes = CAST(:category_codes AS jsonb),
                    package_codes = CAST(:package_codes AS jsonb),
                    updated_by = :username,
                    updated_at = CURRENT_TIMESTAMP
                WHERE username = :username
            """)

            self.db.execute(update_query, {
                "test_codes": json.dumps(test_codes),
                "category_codes": json.dumps(category_codes),
                "package_codes": json.dumps(package_codes),
                "username": username,
            })

            self.db.commit()
            return {"message": f"Item '{code}' removed from {removed_from} successfully"}

        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
