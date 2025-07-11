from pydantic import EmailStr, BaseModel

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
