from sqlalchemy import Column, String, Float, Text, Boolean, TIMESTAMP, Integer
from sqlalchemy.sql import func
from calllabs.utils.database import Base
from calllabs.config.constants import SCHEMA, CATEGORIES_TABLE
from typing import List

class Categories(Base):
    __tablename__ = CATEGORIES_TABLE
    __table_args__ = {"schema": SCHEMA}

    category_uid = Column(Integer, primary_key=True, autoincrement=True)
    category_name = Column(String, nullable=False)
    category_code = Column(String)
    category_type = Column(String)
    category_alias = Column(String)
    category_description = Column(Text)
    category_instructions = Column(Text)
    category_discount = Column(Float, default=0.0)
    category_striked_price = Column(Float, nullable=False)
    final_price = Column(Float, nullable=False)
    sample_type = Column(String)
    report_time = Column(String)
    fasting_required = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    child_tests = Column(Text)  # Comma-separated test_uids
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, default=func.now(), onupdate=func.now())
    created_by = Column(String)
    updated_by = Column(String)

    @property
    def child_tests_list(self) -> List[str]:
        return self.child_tests.split(",") if self.child_tests else []