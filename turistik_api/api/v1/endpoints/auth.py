from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from turistik_api.core.config import settings
from turistik_api.core.security import create_tokens, clear_auth_cookies, set_auth_cookies
from turistik_api.schemas.userschema import UserCreate, Token, User as UserSchema
from turistik_api.models.usermodel import User
from turistik_api.models.userrolmodel import UserRole
from turistik_api.models.userstatusmodel import UserStatus
from turistik_api.models.tokenmodel import RefreshToken
from turistik_api.api import db_deps, deps
from turistik_api.core.decorators import require_roles
# create a list of allowed roles
allowed_roles = ["admin", "root", "user","viewer"]

router = APIRouter()

@router.post("/register", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
# @require_roles(allowed_roles)
async def register(
    user_in: UserCreate,
    db: Session = Depends(db_deps.get_db)
):
    """
    Register a new user.
    """
    # Check if user already exists
    user = db.query(User).filter(User.email == user_in.email).first()
    if user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    
    # Validate user role exists
    user_role = db.query(UserRole).filter(UserRole.user_rol_id == user_in.user_rol_id).first()
    if not user_role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user role",
        )
    
    # Validate user status exists
    user_status = db.query(UserStatus).filter(UserStatus.user_status_id == user_in.user_status_id).first()
    if not user_status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user status",
        )
    
    # Create new user
    hashed_password = User.get_password_hash(user_in.password)
    db_user = User(
        email=user_in.email,
        name=user_in.name,
        user_rol_id=user_in.user_rol_id,
        user_status_id=user_in.user_status_id,
        hashed_password=hashed_password,
        date_created=datetime.utcnow(),
        created_by=user_in.created_by,
        updated_by=user_in.updated_by,
        is_deleted=False,
        is_active=True
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.post("/login", response_model=Token)
async def login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(db_deps.get_db)
):
    """
    OAuth2 compatible token login, get an access token for future requests.
    Also sets user role in cookies.
    """
    # Find user by email
    user = db.query(User).filter(
        User.email == form_data.username,
        User.is_deleted == False,
        User.is_active == True
    ).first()
    
    # Verify user exists and password is correct
    if not user or not user.verify_password(form_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get user's role
    user_role = db.query(UserRole).filter(UserRole.user_rol_id == user.user_rol_id).first()
    if not user_role:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User role not found",
        )
    
    # Create access and refresh tokens
    access_token, refresh_token = create_tokens(user, db)
    
    # Set cookies including user role
    set_auth_cookies(response, access_token, refresh_token, user_role.rol_name)
    
    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}

@router.post("/logout")
async def logout(
    response: Response,
    current_user: User = Depends(deps.get_current_user),
    db: Session = Depends(db_deps.get_db)
):
    """
    Logout the current user by clearing the auth cookies and revoking refresh tokens.
    """
    # Revoke all refresh tokens for the user
    db.query(RefreshToken).filter(
        RefreshToken.user_id == current_user.user_id,
        RefreshToken.revoked == False
    ).update({"revoked": True})
    db.commit()
    
    clear_auth_cookies(response)
    return {"message": "Successfully logged out"}

@router.get("/me", response_model=UserSchema)
@require_roles(allowed_roles)
async def read_users_me(
    current_user: User = Depends(deps.get_current_user)
):
    """
    Get current user information.
    """
    if current_user.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User account has been deleted"
        )
    return current_user 