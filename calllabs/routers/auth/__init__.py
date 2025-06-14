from sqlalchemy.orm import Session
from fastapi import APIRouter,Depends
from calllabs.utils.database import get_db
from calllabs.auth.models import UserSignUp
from calllabs.auth.models import EmailRequest
from calllabs.auth.services import UserService
from calllabs.auth.models import EmailOTPVerifyRequest

router = APIRouter(prefix = "/authenticate",tags=["Authentication"])

@router.post("/signup")
async def signup(user: UserSignUp, db: Session = Depends(get_db)):
    service = UserService(db=db)
    return await service.signup(user)

@router.post("/send-otp")
async def send_otp_to_user(request: EmailRequest, db: Session = Depends(get_db)):
    service = UserService(db=db)
    return await service.send_otp_to_user(request=request)

@router.post("/verify-otp")
async def verify_otp(request: EmailOTPVerifyRequest, db: Session = Depends(get_db)):
    service = UserService(db=db)
    return await service.verify_otp(request=request)