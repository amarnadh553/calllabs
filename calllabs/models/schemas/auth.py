from calllabs.config.base import Base
from calllabs.utils.utilities import get_uuid
from calllabs.config.constants import SCHEMA, USER_OTP_TABLE, USERS_TABLE
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, func




class User(Base):

    __tablename__ = USERS_TABLE
    __table_args__ = {"schema": SCHEMA}
    
    uid = Column(Integer, primary_key=True, autoincrement=True)   
    username = Column(String, unique=True, index=True)
    first_name = Column(String, index=True)
    last_name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    phone_number = Column(Integer, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default="patient")
    is_disabled = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class UserOTP(Base):
    __tablename__ = USER_OTP_TABLE
    __table_args__ = {"schema": SCHEMA}

    user_uid = Column(String, ForeignKey(f"{SCHEMA}.users.uid"), primary_key=True)
    otp = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())