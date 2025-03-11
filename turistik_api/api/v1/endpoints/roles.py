from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, UTC, timedelta

from turistik_api.api import db_deps, deps
from turistik_api.models.usermodel import User
from turistik_api.models.userrolmodel import UserRole
from turistik_api.schemas.userschema import UserRoleCreate, UserRoleUpdate, UserRole as UserRoleSchema
from turistik_api.core.decorators import require_roles
# create a list of allowed roles
allowed_roles = ["admin", "root"]

router = APIRouter()

@router.get("/", response_model=List[UserRoleSchema])
@require_roles(allowed_roles)
async def get_roles(
    response: Response,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(db_deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Get all user roles. Only accessible by admins and managers.
    Also sets a cookie with the current user's role.
    """
    # Set user role in cookie
    response.set_cookie(
        key="user_role",
        value=current_user.role.rol_name if current_user.role else "",
        httponly=True,  # Prevents JavaScript access
        secure=True,    # Only sent over HTTPS
        samesite="lax", # Provides CSRF protection
        max_age=3600,   # Cookie expires in 1 hour
        path="/"        # Cookie available across all paths
    )
    
    roles = db.query(UserRole).filter(
        UserRole.is_deleted == False
    ).offset(skip).limit(limit).all()
    return roles

@router.post("/", response_model=UserRoleSchema, status_code=status.HTTP_201_CREATED)
@require_roles(allowed_roles)
async def create_role(
    role_in: UserRoleCreate,
    db: Session = Depends(db_deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Create a new user role. Only accessible by admins.
    """
    # Check if role already exists
    db_role = db.query(UserRole).filter(UserRole.rol_name == role_in.rol_name).first()
    if db_role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role already exists"
        )
    
    # Create new role
    db_role = UserRole(
        rol_name=role_in.rol_name,
        date_created=datetime.now(UTC),
        created_by=current_user.email,
        updated_by=current_user.email,
        is_deleted=False
    )
    db.add(db_role)
    db.commit()
    db.refresh(db_role)
    return db_role

@router.put("/{role_id}", response_model=UserRoleSchema)
@require_roles(allowed_roles)
async def update_role(
    role_id: int,
    role_in: UserRoleUpdate,
    db: Session = Depends(db_deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Update a user role. Only accessible by admins.
    """
    # Get existing role
    db_role = db.query(UserRole).filter(
        UserRole.user_rol_id == role_id,
        UserRole.is_deleted == False
    ).first()
    if not db_role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )
    
    # Check if new name already exists
    if role_in.rol_name:
        existing_role = db.query(UserRole).filter(
            UserRole.rol_name == role_in.rol_name,
            UserRole.user_rol_id != role_id
        ).first()
        if existing_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Role name already exists"
            )
        db_role.rol_name = role_in.rol_name
    
    db_role.updated_by = current_user.email
    db.commit()
    db.refresh(db_role)
    return db_role

@router.delete("/{role_id}")
@require_roles(allowed_roles)
async def delete_role(
    role_id: int,
    db: Session = Depends(db_deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Soft delete a user role. Only accessible by admins.
    """
    # Get existing role
    db_role = db.query(UserRole).filter(
        UserRole.user_rol_id == role_id,
        UserRole.is_deleted == False
    ).first()
    if not db_role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )
    
    # Check if role is in use
    users_with_role = db.query(User).filter(
        User.user_rol_id == role_id,
        User.is_deleted == False
    ).count()
    if users_with_role > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete role that is assigned to users"
        )
    
    db_role.is_deleted = True
    db_role.date_deleted = datetime.now(UTC)
    db_role.updated_by = current_user.email
    db.commit()
    return {"message": "Role deleted successfully"} 