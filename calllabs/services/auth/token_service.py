from jose import jwt
from sqlalchemy.orm import Session
from calllabs.models.schemas.auth import User, UserOTP
from datetime import datetime, timedelta, timezone
from calllabs.utils.messages.test_messages import TestMessages
from calllabs.utils.messages.auth_messages import AuthExceptions
from calllabs.utils import generic_output_formatter, generate_otp
from calllabs.utils.utilities import send_otp_email, get_password_hash
from calllabs.models.auth.auth_models import UserSignUp, EmailRequest, EmailOTPVerifyRequest


class UserService:

    def __init__(self, db: Session):
        self.db = db

    @generic_output_formatter(failed_message=TestMessages.VERIFY_USER_FAILED, message=TestMessages.VERIFY_USER)
    async def signup(self, user: UserSignUp):

        if self.db.query(User).filter(User.email == user.email).first():
            raise AuthExceptions.email_already_registered_exception

        if self.db.query(User).filter(User.phone_number == user.phone_number).first():
            raise AuthExceptions.phone_already_registered_exception

        hashed_password = get_password_hash(user.password)
        user_data = user.dict(exclude={"password", "confirm_password"})
        db_user = User(**user_data, hashed_password=hashed_password)

        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        result = {"uid": db_user.uid,"username": db_user.username,"email": db_user.email}
        return result
    
    @generic_output_formatter(failed_message=TestMessages.UNABLE_SEND_OTP, message=TestMessages.SEND_OTP)
    async def send_otp_to_user(self, request: EmailRequest):
        user = self.db.query(User).filter(User.email == request.email).first()
        if not user:
            raise AuthExceptions.email_not_registered_exception
        otp = generate_otp()
        otp_entry = self.db.query(UserOTP).filter(UserOTP.user_uid == user.uid).first()
        if otp_entry:
            otp_entry.otp = otp
            otp_entry.created_at = datetime.utcnow()
        else:
            otp_entry = UserOTP(user_uid=user.uid,otp=otp,created_at=datetime.utcnow())
            self.db.add(otp_entry)
        self.db.commit()
        
        if not send_otp_email(to_email=request.email, otp=otp, db=self.db):
            raise AuthExceptions.failed_to_send_otp_exception

        return {"email": request.email}
    
    @generic_output_formatter(failed_message=TestMessages.OTP_VERIFICATION_FAILED, message=TestMessages.OTP_VERIFIED)
    async def verify_otp(self, request: EmailOTPVerifyRequest):

        user = self.db.query(User).filter(User.email == request.email).first()
        if not user:
            raise AuthExceptions.email_not_registered_exception
        otp_entry = self.db.query(UserOTP).filter(UserOTP.user_uid == user.uid).first()
        if not otp_entry:
            raise AuthExceptions.otp_verification_failed_exception

        if otp_entry.otp != request.otp:
            raise AuthExceptions.otp_verification_failed_exception 

        return {"email": request.email}

class TokenService:

    SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
    ALGORITHM = "HS256"

    @classmethod
    def create_access_token(cls, data: dict, expires_minutes: int = 30) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, cls.SECRET_KEY, algorithm=cls.ALGORITHM)

    @classmethod
    def create_refresh_token(cls, data: dict, expires_days: int = 7) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(days=expires_days)
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, cls.SECRET_KEY, algorithm=cls.ALGORITHM)

    @classmethod
    def decode_token(cls, token: str) -> dict:
        return jwt.decode(token, cls.SECRET_KEY, algorithms=[cls.ALGORITHM])


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    @generic_output_formatter(failed_message=TestMessages.LOGIN_FAILED, message=TestMessages.LOGIN_SUCCESS)
    async def login_with_email_otp(self, request: EmailOTPVerifyRequest):
        user = self.db.query(User).filter(User.email == request.email).first()
        if not user:
            raise AuthExceptions.email_not_registered_exception

        otp_entry = self.db.query(UserOTP).filter(UserOTP.user_uid == user.uid).first()
        if not otp_entry or otp_entry.otp != request.otp:
            raise AuthExceptions.otp_verification_failed_exception

        # Optional: delete OTP after successful login
        self.db.delete(otp_entry)
        self.db.commit()

        payload = {"email": user.email, "uid": user.uid, "role": user.role}
        access_token = TokenService.create_access_token(payload)
        refresh_token = TokenService.create_refresh_token(payload)

        return {
            "email": user.email,
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
