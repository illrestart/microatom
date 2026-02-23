from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.common import ResponseModel
from app.services.user_service import UserService
from app.middleware.auth import get_current_user, get_current_admin
from app.models.user import User
from app.models.admin import Admin

router = APIRouter()


@router.get("/", response_model=ResponseModel[List[UserResponse]])
async def get_users(
    skip: int = 0,
    limit: int = 20,
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Get list of users (admin only)"""
    users = await UserService.get_users(db, skip=skip, limit=limit)
    return ResponseModel(
        data=[UserResponse.model_validate(u) for u in users],
    )


@router.get("/{user_id}", response_model=ResponseModel[UserResponse])
async def get_user(
    user_id: int,
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Get user by ID (admin only)"""
    user = await UserService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return ResponseModel(
        data=UserResponse.model_validate(user),
    )


@router.put("/me", response_model=ResponseModel[UserResponse])
async def update_current_user(
    data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update current user profile"""
    user = await UserService.update_user(db, current_user, data)
    return ResponseModel(
        data=UserResponse.model_validate(user),
        message="Profile updated successfully",
    )


@router.delete("/{user_id}", response_model=ResponseModel)
async def delete_user(
    user_id: int,
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Delete user (admin only)"""
    user = await UserService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    await UserService.delete_user(db, user)
    return ResponseModel(message="User deleted successfully")
