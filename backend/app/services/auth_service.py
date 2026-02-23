from typing import Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.user import User
from app.models.oauth import OAuthAccount
from app.schemas.auth import OAuthUserInfo, TokenResponse
from app.core.security import create_access_token, create_refresh_token


class AuthService:
    @staticmethod
    async def get_or_create_user_by_oauth(
        db: AsyncSession,
        oauth_info: OAuthUserInfo,
    ) -> User:
        """Get existing user or create new one based on OAuth info"""
        # Check if OAuth account exists
        result = await db.execute(
            select(OAuthAccount).where(
                OAuthAccount.provider == oauth_info.provider,
                OAuthAccount.provider_user_id == oauth_info.provider_user_id,
            )
        )
        oauth_account = result.scalar_one_or_none()

        if oauth_account:
            # Update last login
            user_result = await db.execute(
                select(User).where(User.id == oauth_account.user_id)
            )
            user = user_result.scalar_one()
            user.last_login_at = datetime.utcnow()
            await db.commit()
            return user

        # Check if user exists by email
        result = await db.execute(
            select(User).where(User.email == oauth_info.email)
        )
        user = result.scalar_one_or_none()

        if not user:
            # Create new user
            user = User(
                email=oauth_info.email,
                username=oauth_info.name,
                avatar_url=oauth_info.avatar_url,
                status="active",
                email_verified_at=datetime.utcnow(),
                last_login_at=datetime.utcnow(),
            )
            db.add(user)
            await db.flush()

        # Create OAuth account
        oauth_account = OAuthAccount(
            user_id=user.id,
            provider=oauth_info.provider,
            provider_user_id=oauth_info.provider_user_id,
            raw_data=oauth_info.raw_data,
        )
        db.add(oauth_account)
        await db.commit()
        await db.refresh(user)

        return user

    @staticmethod
    def create_tokens_for_user(user: User) -> TokenResponse:
        """Create access and refresh tokens for user"""
        token_data = {
            "sub": str(user.id),
            "uuid": user.uuid,
            "email": user.email,
            "type": "user",
        }
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        )

    @staticmethod
    async def get_user_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
        """Get user by ID"""
        result = await db.execute(
            select(User).where(User.id == user_id, User.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()
