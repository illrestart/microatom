from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.config import settings
from app.core.security import verify_token, create_access_token, create_refresh_token
from app.schemas.auth import TokenResponse, TokenRefresh
from app.schemas.user import UserResponse
from app.schemas.common import ResponseModel
from app.services.oauth_service import OAuthService
from app.services.auth_service import AuthService
from app.middleware.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/oauth/{provider}")
async def oauth_login(provider: str):
    """Initiate OAuth login"""
    if provider == "google":
        auth_url = OAuthService.get_google_auth_url()
    elif provider == "facebook":
        auth_url = OAuthService.get_facebook_auth_url()
    else:
        raise HTTPException(status_code=400, detail="Unsupported OAuth provider")

    return RedirectResponse(url=auth_url)


@router.get("/oauth/{provider}/callback")
async def oauth_callback(
    provider: str,
    code: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """Handle OAuth callback"""
    if provider == "google":
        oauth_info = await OAuthService.get_google_user_info(code)
    elif provider == "facebook":
        oauth_info = await OAuthService.get_facebook_user_info(code)
    else:
        raise HTTPException(status_code=400, detail="Unsupported OAuth provider")

    if not oauth_info:
        raise HTTPException(status_code=400, detail="Failed to get user info from OAuth provider")

    user = await AuthService.get_or_create_user_by_oauth(db, oauth_info)
    tokens = AuthService.create_tokens_for_user(user)

    # Redirect to frontend with tokens
    redirect_url = f"{settings.FRONTEND_URL}/oauth/callback?access_token={tokens.access_token}&refresh_token={tokens.refresh_token}"
    return RedirectResponse(url=redirect_url)


@router.post("/token/refresh", response_model=ResponseModel[TokenResponse])
async def refresh_token(
    data: TokenRefresh,
    db: AsyncSession = Depends(get_db),
):
    """Refresh access token"""
    payload = verify_token(data.refresh_token, token_category="refresh")
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    user_id = int(payload.get("sub"))
    user = await AuthService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    tokens = AuthService.create_tokens_for_user(user)
    return ResponseModel(
        data=tokens,
        message="Token refreshed successfully",
    )


@router.post("/logout", response_model=ResponseModel)
async def logout(current_user: User = Depends(get_current_user)):
    """Logout user"""
    # In a production app, you might want to blacklist the token
    return ResponseModel(message="Logged out successfully")


@router.get("/me", response_model=ResponseModel[UserResponse])
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user info"""
    return ResponseModel(
        data=UserResponse.model_validate(current_user),
    )
