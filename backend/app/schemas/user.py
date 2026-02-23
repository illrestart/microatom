from typing import Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime


class UserBase(BaseModel):
    email: EmailStr
    username: Optional[str] = None
    avatar_url: Optional[str] = None
    phone: Optional[str] = None


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    username: Optional[str] = None
    avatar_url: Optional[str] = None
    phone: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    uuid: str
    email: str
    username: Optional[str] = None
    avatar_url: Optional[str] = None
    phone: Optional[str] = None
    status: str
    email_verified_at: Optional[datetime] = None
    last_login_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserInDB(UserBase):
    id: int
    uuid: str
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
