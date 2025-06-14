from pydantic import EmailStr
from pydantic import BaseModel

class UserSignUp(BaseModel):
    username: str
    first_name: str
    last_name: str
    email: str
    phone_number:int
    password: str
    confirm_password: str 

class UserSignIn(BaseModel):
    username: str
    phone_number:int
    password: str

class EmailRequest(BaseModel):
    email: EmailStr

class EmailOTPVerifyRequest(BaseModel):
    email: EmailStr
    otp: str
