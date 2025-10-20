from fastapi import Request
from typing import Annotated
from datetime import timedelta
from sqlalchemy.orm import Session
from calllabs.auth.db_models import Token
from calllabs.utils.database import get_db
from fastapi import APIRouter,Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm, HTTPBearer
from calllabs.services.auth.token_service import AuthService, UserService
from calllabs.models.auth.auth_models import UserSignUp, EmailRequest, EmailOTPVerifyRequest
from calllabs.auth import create_token, authenticate_user, validate_refresh_token

security = HTTPBearer()
router = APIRouter(prefix = "/authenticate",tags=["Authentication"])


ACCESS_TOKEN_EXPIRE_MINUTES = 60
REFRESH_TOKEN_EXPIRE_MINUTES = 1440


@router.post("/signup")
async def signup(user: UserSignUp, db: Session = Depends(get_db)):
    service = UserService(db=db)
    return await service.signup(user)

@router.post("/send-otp")
async def send_otp_to_email(request: EmailRequest, db: Session = Depends(get_db)):
    service = UserService(db=db)
    return await service.send_otp_to_user(request=request)

@router.post("/login")
async def login_with_otp(request: EmailOTPVerifyRequest,db: Session = Depends(get_db)):
    service = AuthService(db)
    response = await service.login_with_email_otp(request)
    user = response["result"]
    if user is None:
        raise HTTPException(status_code=400,detail=response["message"] or "Invalid credentials")
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    refresh_token_expires = timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUTES)
    access_token = create_token(data={"sub": user.username, "role": user.role},expires_delta=access_token_expires)
    refresh_token = create_token(data={"sub": user.username, "role": user.role},expires_delta=refresh_token_expires)
    result_payload = {"email": user.email,"access_token": access_token, "refresh_token": refresh_token}
    return {"result": result_payload,"status": response["status"],"message": response["message"],"error": response["error"]}

@router.post("/token")
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()],db: Session = Depends(get_db)) -> Token:
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    refresh_token_expires = timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUTES)
    access_token = create_token(data={"sub": user.username, "role": user.role}, expires_delta=access_token_expires)
    refresh_token = create_token(data={"sub": user.username, "role": user.role}, expires_delta=refresh_token_expires)
    return Token(access_token=access_token, refresh_token=refresh_token)

@router.post("/refresh")
async def refresh_access_token(request: Request,token: str,db: Session = Depends(get_db)):
    user, old_refresh_token = await validate_refresh_token(token, db)
    access_token = create_token({"sub": user.username, "role": user.role},timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    new_refresh_token = create_token({"sub": user.username, "role": user.role},timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUTES))
    return Token(access_token=access_token, refresh_token=new_refresh_token)



