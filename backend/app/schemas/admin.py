from typing import Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime


class AdminBase(BaseModel):
    username: str
    email: EmailStr


class AdminCreate(AdminBase):
    password: str
    role: str = "admin"


class AdminUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    role: Optional[str] = None
    status: Optional[str] = None


class AdminLogin(BaseModel):
    username: str
    password: str


class AdminResponse(BaseModel):
    id: int
    uuid: str
    username: str
    email: str
    role: str
    status: str
    totp_enabled: bool
    last_login_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AdminLoginResponse(BaseModel):
    requires_2fa: bool
    temp_token: Optional[str] = None
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    admin: Optional[AdminResponse] = None


class AdminInDB(AdminBase):
    id: int
    uuid: str
    password_hash: str
    role: str
    status: str
    totp_enabled: bool
    totp_secret: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
