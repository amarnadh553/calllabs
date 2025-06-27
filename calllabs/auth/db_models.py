from pydantic import BaseModel
from typing import Optional

class UserAuth(BaseModel):
    username: str
    email: str
    role: str
    is_disabled: Optional[bool] = False
    hashed_password: str


class Token(BaseModel):
    access_token: str | None = None
    refresh_token: str | None = None