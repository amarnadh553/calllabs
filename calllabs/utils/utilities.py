import uuid
from passlib.context import CryptContext
from calllabs.utils.mail_service import email 
from sqlalchemy.orm import Session




pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

def get_uuid():
    return str(uuid.uuid4()).replace("-", "")


def send_otp_email(to_email: str, otp: str, db: Session) -> bool:
    """
    Sends an OTP email to the specified recipient using styled HTML content and personalized greeting.
    """
    from calllabs.models.schemas.auth import User
    user = db.query(User).filter(User.email == to_email).first()
    first_name = user.first_name if user else ""
    last_name = user.last_name if user else ""

    full_name = f"{first_name} {last_name}".strip()
    greeting_name = full_name if full_name else "User"

    subject = "Your One-Time Password (OTP) for Verification"
    
    body = f"""
    <html>
      <head>
        <style>
          body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: #f4f4f4;
            margin: 0;
            padding: 0;
          }}
          .container {{
            background-color: #ffffff;
            width: 90%;
            max-width: 600px;
            margin: 40px auto;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.05);
          }}
          h2 {{
            color: #333;
          }}
          .otp {{
            font-size: 36px;
            font-weight: bold;
            color: #2e86de;
            margin: 20px 0;
            text-align: center;
            letter-spacing: 4px;
          }}
          p {{
            font-size: 16px;
            color: #555;
          }}
          .footer {{
            margin-top: 30px;
            font-size: 13px;
            color: #aaa;
            text-align: center;
          }}
        </style>
      </head>
      <body>
        <div class="container">
          <h2>Hello {greeting_name},</h2>
          <p>Thank you for using our service.</p>
          <p>You are receiving this email to verify your identity. Please use the following OTP to complete your action:</p>
          <div class="otp">{otp}</div>
          <p>This OTP is valid for <strong>10 minutes</strong>.</p>
          <p>If you did not request this, please ignore this message.</p>
          <div class="footer">
            &copy; 2025 Your Company Name. All rights reserved.
          </div>
        </div>
      </body>
    </html>
    """

    return email().send_notification(to=to_email, subject=subject, body=body)

from datetime import datetime

def add_audit_fields(data: dict, action: str, username: str = "system") -> dict:
    """
    Adds or updates audit fields for create, update, delete actions.
    """
    now = datetime.utcnow()

    if action == "create":
        data["created_at"] = now
        data["created_by"] = username
        data["updated_at"] = now
        data["updated_by"] = username
    elif action in ["update", "delete"]:
        data["updated_at"] = now
        data["updated_by"] = username

    return data

