from typing import Optional, Literal
from pydantic import BaseModel


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefresh(BaseModel):
    refresh_token: str


class OAuthCallback(BaseModel):
    code: str
    state: Optional[str] = None


class TwoFactorSetup(BaseModel):
    secret: str
    qr_code_base64: str
    uri: str


class TwoFactorVerify(BaseModel):
    temp_token: str
    totp_code: str


class TwoFactorEnable(BaseModel):
    totp_code: str


class OAuthUserInfo(BaseModel):
    provider: Literal["google", "facebook"]
    provider_user_id: str
    email: str
    name: Optional[str] = None
    avatar_url: Optional[str] = None
    raw_data: Optional[dict] = None
