from pydantic import EmailStr, BaseModel, Field, model_validator
from calllabs.auth.models import UserRoles

import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")

class UserSignUp(BaseModel):
    username: str
    first_name: str
    last_name: str
    email: str
    phone_number:int
    password: str
    confirm_password: str
    is_disabled:bool=False

class UserSignIn(BaseModel):
    username: str
    phone_number:int
    password: str

class EmailRequest(BaseModel):
    email: EmailStr

class EmailOTPVerifyRequest(BaseModel):
    email: EmailStr
    otp: str



class CreateUser(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    phone_number: int = Field(..., ge=1000000000, le=9999999999)
    password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str = Field(..., min_length=8, max_length=128)
    role: UserRoles

    @model_validator(mode="after")
    def validate_passwords(self):
        if self.password != self.confirm_password:
            raise ValueError("Password and Confirm Password do not match.")
        return self