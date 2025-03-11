from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from turistik_api.api import db_deps, deps
from turistik_api.models.usermodel import User
from turistik_api.models.userstatusmodel import UserStatus
from turistik_api.schemas.userschema import UserStatusCreate, UserStatusUpdate, UserStatusBase
from turistik_api.core.decorators import require_roles
# create a list of allowed roles
allowed_roles = ["admin", "root"]

router = APIRouter()

@router.get("/", response_model=List[UserStatusBase])
@require_roles(allowed_roles)
async def get_statuses(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(db_deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Get all user statuses.
    """
    statuses = db.query(UserStatus).filter(
        UserStatus.is_deleted == False
    ).offset(skip).limit(limit).all()
    print(statuses)
    return statuses

@router.post("/", response_model=UserStatusBase, status_code=status.HTTP_201_CREATED)
@require_roles(allowed_roles)
async def create_status(
    status_in: UserStatusCreate,
    db: Session = Depends(db_deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Create a new user status.
    """
    # Check if status already exists
    db_status = db.query(UserStatus).filter(UserStatus.user_status_name == status_in.user_status_name).first()
    if db_status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status already exists"
        )
    
    # Create new status
    db_status = UserStatus(
        user_status_name=status_in.user_status_name,
        date_created=datetime.utcnow(),
        created_by=current_user.email,
        updated_by=current_user.email,
        is_deleted=False
    )
    db.add(db_status)
    db.commit()
    db.refresh(db_status)
    return db_status

@router.put("/{status_id}", response_model=UserStatusBase)
@require_roles(allowed_roles)
async def update_status(
    status_id: int,
    status_in: UserStatusUpdate,
    db: Session = Depends(db_deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Update a user status.
    """
    # Get existing status
    db_status = db.query(UserStatus).filter(
        UserStatus.user_status_id == status_id,
        UserStatus.is_deleted == False
    ).first()
    if not db_status:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Status not found"
        )
    
    # Check if new name already exists
    if status_in.user_status_name:
        existing_status = db.query(UserStatus).filter(
            UserStatus.user_status_name == status_in.user_status_name,
            UserStatus.user_status_id != status_id
        ).first()
        if existing_status:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Status name already exists"
            )
        db_status.user_status_name = status_in.user_status_name
    
    db_status.updated_by = current_user.email
    db.commit()
    db.refresh(db_status)
    return db_status

@router.delete("/{status_id}")
@require_roles(allowed_roles)
async def delete_status(
    status_id: int,
    db: Session = Depends(db_deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Soft delete a user status.
    """
    # Get existing status
    db_status = db.query(UserStatus).filter(
        UserStatus.user_status_id == status_id,
        UserStatus.is_deleted == False
    ).first()
    if not db_status:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Status not found"
        )
    
    # Check if status is in use
    users_with_status = db.query(User).filter(
        User.user_status_id == status_id,
        User.is_deleted == False
    ).count()
    if users_with_status > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete status that is assigned to users"
        )
    
    db_status.is_deleted = True
    db_status.date_deleted = datetime.utcnow()
    db_status.updated_by = current_user.email
    db.commit()
    return {"message": "Status deleted successfully"} 