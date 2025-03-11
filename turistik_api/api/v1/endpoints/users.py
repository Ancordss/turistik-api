from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, UTC

from turistik_api.api import db_deps, deps
from turistik_api.models.usermodel import User
from turistik_api.schemas.userschema import User as UserSchema
from turistik_api.core.decorators import require_roles

# Only admin and root can access these endpoints
allowed_roles = ["admin", "root"]

router = APIRouter()

@router.get("/", response_model=List[UserSchema])
@require_roles(allowed_roles)
async def get_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(db_deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Get all active users with pagination.
    Only accessible by admins and root users.
    """
    users = db.query(User).filter(
        User.is_deleted == False
    ).offset(skip).limit(limit).all()
    return users

@router.get("/{user_id}", response_model=UserSchema)
@require_roles(allowed_roles)
async def get_user_by_id(
    user_id: int,
    db: Session = Depends(db_deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Get a specific user by ID.
    Only accessible by admins and root users.
    """
    user = db.query(User).filter(
        User.user_id == user_id,
        User.is_deleted == False
    ).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.delete("/{user_id}")
@require_roles(allowed_roles)
async def delete_user(
    user_id: int,
    db: Session = Depends(db_deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Soft delete a user.
    Only accessible by admins and root users.
    """
    # Prevent self-deletion
    if user_id == current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    user = db.query(User).filter(
        User.user_id == user_id,
        User.is_deleted == False
    ).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Soft delete the user
    user.is_deleted = True
    user.date_deleted = datetime.now(UTC)
    user.updated_by = current_user.email
    db.commit()
    
    return {"message": "User deleted successfully"} 