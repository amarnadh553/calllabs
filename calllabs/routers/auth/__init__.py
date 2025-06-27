from fastapi import Header
from fastapi import HTTPException
from sqlalchemy.orm import Session
from fastapi import APIRouter,Depends
from calllabs.utils.database import get_db
from calllabs.models.auth.auth_models import UserSignUp, EmailRequest, EmailOTPVerifyRequest
from calllabs.services.auth.token_service import AuthService, UserService


router = APIRouter(prefix = "/authenticate",tags=["Authentication"])

@router.post("/signup")
async def signup(user: UserSignUp, db: Session = Depends(get_db)):
    service = UserService(db=db)
    return await service.signup(user)

@router.post("/send-otp")
async def send_otp_to_email(request: EmailRequest, db: Session = Depends(get_db)):
    service = UserService(db=db)
    return await service.send_otp_to_user(request=request)

# @router.post("/verify-otp")
# async def verify_otp(request: EmailOTPVerifyRequest, db: Session = Depends(get_db)):
#     service = UserService(db=db)
#     return await service.verify_otp(request=request)

@router.post("/login")
async def login_with_otp(request: EmailOTPVerifyRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return await service.login_with_email_otp(request)