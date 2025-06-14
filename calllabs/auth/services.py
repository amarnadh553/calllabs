from datetime import datetime
from sqlalchemy.orm import Session
from calllabs.auth.db_models import User, UserOTP
from calllabs.utils.utilities import send_otp_email
from calllabs.utils.utilities import get_password_hash
from calllabs.utils import generic_output_formatter, generate_otp
from calllabs.auth.models import UserSignUp, EmailRequest, EmailOTPVerifyRequest

from calllabs.config.constants import VERIFY_USER_FAILED, VERIFY_USER
from calllabs.exceptions import (email_already_registered_exception,
                                 phone_already_registered_exception,
                                 failed_to_send_otp_exception,
                                 email_not_registered_exception,
                                 otp_verification_failed_exception)
from calllabs.config.constants import (VERIFY_USER, VERIFY_USER_FAILED,
                                       OTP_VERIFIED, OTP_VERIFICATION_FAILED,
                                       SEND_OTP, UNABLE_SEND_OTP
                                       )

OTP_EXPIRY_MINUTES = 5


class UserService:

    def __init__(self, db: Session):
        self.db = db

    @generic_output_formatter(failed_message=VERIFY_USER_FAILED, message=VERIFY_USER)
    async def signup(self, user: UserSignUp):

        if self.db.query(User).filter(User.email == user.email).first():
            raise email_already_registered_exception

        if self.db.query(User).filter(User.phone_number == user.phone_number).first():
            raise phone_already_registered_exception

        hashed_password = get_password_hash(user.password)
        user_data = user.dict(exclude={"password", "confirm_password"})
        db_user = User(**user_data, hashed_password=hashed_password)

        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        result = {"uid": db_user.uid,"username": db_user.username,"email": db_user.email}
        return result
    
    @generic_output_formatter(failed_message=UNABLE_SEND_OTP, message=SEND_OTP)
    async def send_otp_to_user(self, request: EmailRequest):
        user = self.db.query(User).filter(User.email == request.email).first()
        if not user:
            raise email_not_registered_exception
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
            raise failed_to_send_otp_exception

        return {"email": request.email}
    
    @generic_output_formatter(failed_message=OTP_VERIFICATION_FAILED, message=OTP_VERIFIED)
    async def verify_otp(self, request: EmailOTPVerifyRequest):

        user = self.db.query(User).filter(User.email == request.email).first()
        if not user:
            raise email_not_registered_exception
        otp_entry = self.db.query(UserOTP).filter(UserOTP.user_uid == user.uid).first()
        if not otp_entry:
            raise otp_verification_failed_exception

        if otp_entry.otp != request.otp:
            raise otp_verification_failed_exception 

        return {"email": request.email}