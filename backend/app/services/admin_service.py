from typing import Optional, List
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.admin import Admin
from app.schemas.admin import AdminCreate, AdminUpdate, AdminLoginResponse, AdminResponse
from app.schemas.auth import TokenResponse, TwoFactorSetup
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    create_temp_2fa_token,
)
from app.services.totp_service import TOTPService


class AdminService:
    @staticmethod
    async def get_admin_by_username(db: AsyncSession, username: str) -> Optional[Admin]:
        """Get admin by username"""
        result = await db.execute(
            select(Admin).where(
                Admin.username == username,
                Admin.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_admin_by_id(db: AsyncSession, admin_id: int) -> Optional[Admin]:
        """Get admin by ID"""
        result = await db.execute(
            select(Admin).where(
                Admin.id == admin_id,
                Admin.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def authenticate(
        db: AsyncSession,
        username: str,
        password: str,
    ) -> AdminLoginResponse:
        """Authenticate admin with username and password"""
        admin = await AdminService.get_admin_by_username(db, username)

        if not admin:
            return AdminLoginResponse(requires_2fa=False)

        if admin.status != "active":
            return AdminLoginResponse(requires_2fa=False)

        if not verify_password(password, admin.password_hash):
            # Increment login attempts
            admin.login_attempts += 1
            await db.commit()
            return AdminLoginResponse(requires_2fa=False)

        # Reset login attempts on successful password verification
        admin.login_attempts = 0

        if admin.totp_enabled:
            # Generate temp token for 2FA verification
            temp_token = create_temp_2fa_token({
                "sub": str(admin.id),
                "uuid": admin.uuid,
            })
            await db.commit()
            return AdminLoginResponse(
                requires_2fa=True,
                temp_token=temp_token,
            )

        # No 2FA required, generate full tokens
        admin.last_login_at = datetime.utcnow()
        await db.commit()

        tokens = AdminService.create_tokens_for_admin(admin)
        return AdminLoginResponse(
            requires_2fa=False,
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            admin=AdminResponse.model_validate(admin),
        )

    @staticmethod
    async def verify_2fa(
        db: AsyncSession,
        admin_id: int,
        totp_code: str,
    ) -> Optional[AdminLoginResponse]:
        """Verify 2FA code and return tokens"""
        admin = await AdminService.get_admin_by_id(db, admin_id)
        if not admin or not admin.totp_enabled or not admin.totp_secret:
            return None

        if not TOTPService.verify_totp(admin.totp_secret, totp_code):
            return None

        admin.last_login_at = datetime.utcnow()
        admin.totp_verified_at = datetime.utcnow()
        await db.commit()

        tokens = AdminService.create_tokens_for_admin(admin)
        return AdminLoginResponse(
            requires_2fa=False,
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            admin=AdminResponse.model_validate(admin),
        )

    @staticmethod
    async def setup_2fa(db: AsyncSession, admin_id: int) -> Optional[TwoFactorSetup]:
        """Setup 2FA for admin"""
        admin = await AdminService.get_admin_by_id(db, admin_id)
        if not admin:
            return None

        secret = TOTPService.generate_secret()
        uri = TOTPService.get_totp_uri(secret, admin.email)
        qr_code = TOTPService.generate_qr_code(uri)

        # Store secret temporarily (not enabled yet)
        admin.totp_secret = secret
        await db.commit()

        return TwoFactorSetup(
            secret=secret,
            qr_code_base64=qr_code,
            uri=uri,
        )

    @staticmethod
    async def enable_2fa(
        db: AsyncSession,
        admin_id: int,
        totp_code: str,
    ) -> bool:
        """Enable 2FA after verifying code"""
        admin = await AdminService.get_admin_by_id(db, admin_id)
        if not admin or not admin.totp_secret:
            return False

        if not TOTPService.verify_totp(admin.totp_secret, totp_code):
            return False

        admin.totp_enabled = True
        admin.totp_verified_at = datetime.utcnow()
        admin.backup_codes = TOTPService.generate_backup_codes()
        await db.commit()
        return True

    @staticmethod
    async def disable_2fa(db: AsyncSession, admin_id: int) -> bool:
        """Disable 2FA"""
        admin = await AdminService.get_admin_by_id(db, admin_id)
        if not admin:
            return False

        admin.totp_enabled = False
        admin.totp_secret = None
        admin.backup_codes = None
        await db.commit()
        return True

    @staticmethod
    def create_tokens_for_admin(admin: Admin) -> TokenResponse:
        """Create access and refresh tokens for admin"""
        token_data = {
            "sub": str(admin.id),
            "uuid": admin.uuid,
            "username": admin.username,
            "role": admin.role,
            "type": "admin",
        }
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        )

    @staticmethod
    async def get_admins(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 20,
    ) -> List[Admin]:
        """Get list of admins"""
        result = await db.execute(
            select(Admin)
            .where(Admin.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
            .order_by(Admin.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def create_admin(db: AsyncSession, admin_data: AdminCreate) -> Admin:
        """Create a new admin"""
        admin = Admin(
            username=admin_data.username,
            email=admin_data.email,
            password_hash=get_password_hash(admin_data.password),
            role=admin_data.role,
            status="active",
        )
        db.add(admin)
        await db.commit()
        await db.refresh(admin)
        return admin

    @staticmethod
    async def update_admin(
        db: AsyncSession,
        admin: Admin,
        admin_data: AdminUpdate,
    ) -> Admin:
        """Update admin"""
        update_data = admin_data.model_dump(exclude_unset=True)
        if "password" in update_data:
            update_data["password_hash"] = get_password_hash(update_data.pop("password"))
        for field, value in update_data.items():
            setattr(admin, field, value)
        await db.commit()
        await db.refresh(admin)
        return admin

    @staticmethod
    async def delete_admin(db: AsyncSession, admin: Admin) -> bool:
        """Soft delete admin"""
        admin.deleted_at = datetime.utcnow()
        admin.status = "inactive"
        await db.commit()
        return True
