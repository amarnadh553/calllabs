from sqlalchemy import Column, String, Float, Text, Boolean, TIMESTAMP, Integer
from sqlalchemy.sql import func
from calllabs.utils.database import Base
from calllabs.config.constants import SCHEMA, TESTS_TABLE

class Test(Base):
    
    __tablename__ = TESTS_TABLE
    __table_args__ = {"schema": SCHEMA}

    test_uid = Column(Integer, primary_key=True, autoincrement=True)
    test_name = Column(String, nullable=False)
    test_code = Column(String)
    test_type = Column(String)
    test_alias = Column(Text)
    test_category = Column(String)
    test_description = Column(Text)
    test_instructions = Column(Text)
    test_discount = Column(Float)
    test_striked_price = Column(Float, nullable=False)
    final_price = Column(Float, nullable=False)
    sample_type = Column(String)
    report_time = Column(String)
    fasting_required = Column(Boolean, default=False)
    gender_applicability = Column(String)
    age_restriction = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, default=func.now(), onupdate=func.now())
