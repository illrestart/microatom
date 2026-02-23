from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_token
from app.schemas.admin import AdminLogin, AdminLoginResponse, AdminResponse, AdminCreate, AdminUpdate
from app.schemas.auth import TwoFactorSetup, TwoFactorVerify, TwoFactorEnable, TokenRefresh, TokenResponse
from app.schemas.common import ResponseModel
from app.services.admin_service import AdminService
from app.middleware.auth import get_current_admin, require_role
from app.models.admin import Admin

router = APIRouter()


@router.post("/auth/login", response_model=ResponseModel[AdminLoginResponse])
async def admin_login(
    data: AdminLogin,
    db: AsyncSession = Depends(get_db),
):
    """Admin login with username and password"""
    result = await AdminService.authenticate(db, data.username, data.password)

    if not result.requires_2fa and not result.access_token:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    return ResponseModel(
        data=result,
        message="Login successful" if result.access_token else "2FA verification required",
    )


@router.post("/auth/2fa/verify", response_model=ResponseModel[AdminLoginResponse])
async def verify_2fa(
    data: TwoFactorVerify,
    db: AsyncSession = Depends(get_db),
):
    """Verify 2FA code and complete login"""
    # Verify temp token
    payload = verify_token(data.temp_token, token_category="temp_2fa")
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired temp token")

    admin_id = int(payload.get("sub"))
    result = await AdminService.verify_2fa(db, admin_id, data.totp_code)

    if not result:
        raise HTTPException(status_code=401, detail="Invalid 2FA code")

    return ResponseModel(
        data=result,
        message="2FA verification successful",
    )


@router.post("/auth/2fa/setup", response_model=ResponseModel[TwoFactorSetup])
async def setup_2fa(
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Setup 2FA for admin account"""
    if current_admin.totp_enabled:
        raise HTTPException(status_code=400, detail="2FA is already enabled")

    result = await AdminService.setup_2fa(db, current_admin.id)
    if not result:
        raise HTTPException(status_code=500, detail="Failed to setup 2FA")

    return ResponseModel(
        data=result,
        message="2FA setup initiated. Scan the QR code with Google Authenticator.",
    )


@router.post("/auth/2fa/enable", response_model=ResponseModel)
async def enable_2fa(
    data: TwoFactorEnable,
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Enable 2FA after verifying code"""
    if current_admin.totp_enabled:
        raise HTTPException(status_code=400, detail="2FA is already enabled")

    success = await AdminService.enable_2fa(db, current_admin.id, data.totp_code)
    if not success:
        raise HTTPException(status_code=400, detail="Invalid verification code")

    return ResponseModel(message="2FA enabled successfully")


@router.post("/auth/2fa/disable", response_model=ResponseModel)
async def disable_2fa(
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Disable 2FA"""
    if not current_admin.totp_enabled:
        raise HTTPException(status_code=400, detail="2FA is not enabled")

    success = await AdminService.disable_2fa(db, current_admin.id)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to disable 2FA")

    return ResponseModel(message="2FA disabled successfully")


@router.post("/auth/token/refresh", response_model=ResponseModel[TokenResponse])
async def refresh_admin_token(
    data: TokenRefresh,
    db: AsyncSession = Depends(get_db),
):
    """Refresh admin access token"""
    payload = verify_token(data.refresh_token, token_category="refresh")
    if not payload or payload.get("type") != "admin":
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    admin_id = int(payload.get("sub"))
    admin = await AdminService.get_admin_by_id(db, admin_id)
    if not admin:
        raise HTTPException(status_code=401, detail="Admin not found")

    tokens = AdminService.create_tokens_for_admin(admin)
    return ResponseModel(
        data=tokens,
        message="Token refreshed successfully",
    )


@router.get("/auth/me", response_model=ResponseModel[AdminResponse])
async def get_current_admin_info(current_admin: Admin = Depends(get_current_admin)):
    """Get current admin info"""
    return ResponseModel(
        data=AdminResponse.model_validate(current_admin),
    )


# ==================== Admin Management CRUD ====================

@router.get("/list", response_model=ResponseModel[List[AdminResponse]])
async def get_admins(
    skip: int = 0,
    limit: int = 20,
    current_admin: Admin = Depends(require_role("super_admin")),
    db: AsyncSession = Depends(get_db),
):
    """Get list of admins (super_admin only)"""
    admins = await AdminService.get_admins(db, skip=skip, limit=limit)
    return ResponseModel(
        data=[AdminResponse.model_validate(a) for a in admins],
    )


@router.get("/{admin_id}", response_model=ResponseModel[AdminResponse])
async def get_admin(
    admin_id: int,
    current_admin: Admin = Depends(require_role("super_admin")),
    db: AsyncSession = Depends(get_db),
):
    """Get admin by ID (super_admin only)"""
    admin = await AdminService.get_admin_by_id(db, admin_id)
    if not admin:
        raise HTTPException(status_code=404, detail="Admin not found")
    return ResponseModel(
        data=AdminResponse.model_validate(admin),
    )


@router.post("/create", response_model=ResponseModel[AdminResponse])
async def create_admin(
    data: AdminCreate,
    current_admin: Admin = Depends(require_role("super_admin")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new admin (super_admin only)"""
    # Check if username or email already exists
    existing = await AdminService.get_admin_by_username(db, data.username)
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")

    admin = await AdminService.create_admin(db, data)
    return ResponseModel(
        data=AdminResponse.model_validate(admin),
        message="Admin created successfully",
    )


@router.put("/{admin_id}", response_model=ResponseModel[AdminResponse])
async def update_admin(
    admin_id: int,
    data: AdminUpdate,
    current_admin: Admin = Depends(require_role("super_admin")),
    db: AsyncSession = Depends(get_db),
):
    """Update admin (super_admin only)"""
    admin = await AdminService.get_admin_by_id(db, admin_id)
    if not admin:
        raise HTTPException(status_code=404, detail="Admin not found")

    # Prevent super_admin from being demoted by others
    if admin.role == "super_admin" and current_admin.id != admin.id:
        raise HTTPException(status_code=403, detail="Cannot modify another super_admin")

    admin = await AdminService.update_admin(db, admin, data)
    return ResponseModel(
        data=AdminResponse.model_validate(admin),
        message="Admin updated successfully",
    )


@router.delete("/{admin_id}", response_model=ResponseModel)
async def delete_admin(
    admin_id: int,
    current_admin: Admin = Depends(require_role("super_admin")),
    db: AsyncSession = Depends(get_db),
):
    """Delete admin (super_admin only)"""
    if admin_id == current_admin.id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")

    admin = await AdminService.get_admin_by_id(db, admin_id)
    if not admin:
        raise HTTPException(status_code=404, detail="Admin not found")

    if admin.role == "super_admin":
        raise HTTPException(status_code=403, detail="Cannot delete super_admin")

    await AdminService.delete_admin(db, admin)
    return ResponseModel(message="Admin deleted successfully")
