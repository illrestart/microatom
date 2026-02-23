from typing import Optional
import httpx
from app.core.config import settings
from app.schemas.auth import OAuthUserInfo


class OAuthService:
    GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
    GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
    GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"

    FACEBOOK_AUTH_URL = "https://www.facebook.com/v18.0/dialog/oauth"
    FACEBOOK_TOKEN_URL = "https://graph.facebook.com/v18.0/oauth/access_token"
    FACEBOOK_USERINFO_URL = "https://graph.facebook.com/me"

    @classmethod
    def get_google_auth_url(cls, state: str = None) -> str:
        """Get Google OAuth authorization URL"""
        params = {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "offline",
            "prompt": "consent",
        }
        if state:
            params["state"] = state
        query = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{cls.GOOGLE_AUTH_URL}?{query}"

    @classmethod
    def get_facebook_auth_url(cls, state: str = None) -> str:
        """Get Facebook OAuth authorization URL"""
        params = {
            "client_id": settings.FACEBOOK_CLIENT_ID,
            "redirect_uri": settings.FACEBOOK_REDIRECT_URI,
            "scope": "email,public_profile",
        }
        if state:
            params["state"] = state
        query = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{cls.FACEBOOK_AUTH_URL}?{query}"

    @classmethod
    async def get_google_user_info(cls, code: str) -> Optional[OAuthUserInfo]:
        """Exchange code for token and get user info from Google"""
        async with httpx.AsyncClient() as client:
            # Exchange code for token
            token_response = await client.post(
                cls.GOOGLE_TOKEN_URL,
                data={
                    "client_id": settings.GOOGLE_CLIENT_ID,
                    "client_secret": settings.GOOGLE_CLIENT_SECRET,
                    "code": code,
                    "grant_type": "authorization_code",
                    "redirect_uri": settings.GOOGLE_REDIRECT_URI,
                },
            )
            if token_response.status_code != 200:
                return None

            token_data = token_response.json()
            access_token = token_data.get("access_token")

            # Get user info
            user_response = await client.get(
                cls.GOOGLE_USERINFO_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            if user_response.status_code != 200:
                return None

            user_data = user_response.json()
            return OAuthUserInfo(
                provider="google",
                provider_user_id=user_data["id"],
                email=user_data["email"],
                name=user_data.get("name"),
                avatar_url=user_data.get("picture"),
                raw_data=user_data,
            )

    @classmethod
    async def get_facebook_user_info(cls, code: str) -> Optional[OAuthUserInfo]:
        """Exchange code for token and get user info from Facebook"""
        async with httpx.AsyncClient() as client:
            # Exchange code for token
            token_response = await client.get(
                cls.FACEBOOK_TOKEN_URL,
                params={
                    "client_id": settings.FACEBOOK_CLIENT_ID,
                    "client_secret": settings.FACEBOOK_CLIENT_SECRET,
                    "code": code,
                    "redirect_uri": settings.FACEBOOK_REDIRECT_URI,
                },
            )
            if token_response.status_code != 200:
                return None

            token_data = token_response.json()
            access_token = token_data.get("access_token")

            # Get user info
            user_response = await client.get(
                cls.FACEBOOK_USERINFO_URL,
                params={
                    "fields": "id,name,email,picture.type(large)",
                    "access_token": access_token,
                },
            )
            if user_response.status_code != 200:
                return None

            user_data = user_response.json()
            avatar_url = None
            if "picture" in user_data and "data" in user_data["picture"]:
                avatar_url = user_data["picture"]["data"].get("url")

            return OAuthUserInfo(
                provider="facebook",
                provider_user_id=user_data["id"],
                email=user_data.get("email", ""),
                name=user_data.get("name"),
                avatar_url=avatar_url,
                raw_data=user_data,
            )
