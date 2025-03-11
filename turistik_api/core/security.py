from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status, Response, Cookie
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from uuid import uuid4
import secrets  # Add this import

from turistik_api.core.config import settings
from turistik_api.api import db_deps
from turistik_api.models.usermodel import User
from turistik_api.models.tokenmodel import RefreshToken

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict, db: Session, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    
    # Create a database record for the refresh token
    db_refresh_token = RefreshToken(
        # Don't set the ID - let the database auto-increment it
        token=encoded_jwt,
        expires_at=expire,
        user_id=int(data["sub"])  # Convert user_id to integer
    )
    
    db.add(db_refresh_token)
    db.commit()
    
    return encoded_jwt

def create_tokens(user: User, db: Session):
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    refresh_token_expires = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    
    access_token = create_access_token(
        data={"sub": str(user.user_id)},  # Convert ID to string for JWT
        expires_delta=access_token_expires
    )
    
    refresh_token = create_refresh_token(
        data={"sub": str(user.user_id)},  # Convert ID to string for JWT
        db=db,
        expires_delta=refresh_token_expires
    )
    
    return access_token, refresh_token

def set_auth_cookies(response: Response, access_token: str, refresh_token: str, user_role: str):
    """Set authentication and role cookies with secure parameters"""
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        expires=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax",
        secure=settings.COOKIE_SECURE,
    )
    
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        expires=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        samesite="lax",
        secure=settings.COOKIE_SECURE,
    )

    # Set user role cookie
    response.set_cookie(
        key="user_role",
        value=user_role,
        httponly=True,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # Expire with access token
        expires=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax",
        secure=settings.COOKIE_SECURE,
    )

def clear_auth_cookies(response: Response):
    """Clear all authentication and role cookies"""
    response.delete_cookie(key="access_token")
    response.delete_cookie(key="refresh_token")
    response.delete_cookie(key="user_role")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login", auto_error=False)

# async def get_current_user(
#     response: Response,
#     db: Session = Depends(db_deps.get_db),
#     access_token: Optional[str] = Cookie(None),
#     refresh_token: Optional[str] = Cookie(None)
# ) -> User:
#     # Debug prints
#     print("\n=== Debug Information ===")
#     print("Access Token:", access_token)
#     print("Refresh Token:", refresh_token)
#     print("Response Headers:", dict(response.headers))
#     print("========================\n")

#     if not access_token and not refresh_token:
#         print("No tokens found in cookies!")
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Not authenticated. Please log in.",
#             headers={"WWW-Authenticate": "Bearer"},
#         )

#     # Try access token first
#     if access_token:
#         try:
#             payload = jwt.decode(
#                 access_token, 
#                 settings.SECRET_KEY, 
#                 algorithms=[settings.ALGORITHM]
#             )
#             if payload.get("type") != "access":
#                 raise HTTPException(
#                     status_code=status.HTTP_401_UNAUTHORIZED,
#                     detail="Invalid token type",
#                 )
#             email: str = payload.get("sub")
#             if email is None:
#                 raise HTTPException(
#                     status_code=status.HTTP_401_UNAUTHORIZED,
#                     detail="Invalid token payload",
#                 )
#             user = db.query(User).filter(User.email == email).first()
#             if user is None:
#                 raise HTTPException(
#                     status_code=status.HTTP_401_UNAUTHORIZED,
#                     detail="User not found",
#                 )
#             return user
#         except JWTError:
#             # Token is invalid or expired, continue to refresh token
#             pass

#     # Try refresh token
#     if refresh_token:
#         try:
#             # Verify refresh token in database
#             db_token = db.query(RefreshToken).filter(
#                 RefreshToken.token == refresh_token,
#                 RefreshToken.revoked == False,
#                 RefreshToken.expires_at > datetime.utcnow()
#             ).first()
            
#             if not db_token:
#                 clear_auth_cookies(response)
#                 raise HTTPException(
#                     status_code=status.HTTP_401_UNAUTHORIZED,
#                     detail="Invalid or expired refresh token",
#                 )

#             # Decode refresh token
#             try:
#                 payload = jwt.decode(
#                     refresh_token,
#                     settings.SECRET_KEY,
#                     algorithms=[settings.ALGORITHM]
#                 )
#             except JWTError:
#                 clear_auth_cookies(response)
#                 raise HTTPException(
#                     status_code=status.HTTP_401_UNAUTHORIZED,
#                     detail="Invalid refresh token format",
#                 )

#             email = payload.get("sub")
#             if not email:
#                 clear_auth_cookies(response)
#                 raise HTTPException(
#                     status_code=status.HTTP_401_UNAUTHORIZED,
#                     detail="Invalid refresh token payload",
#                 )

#             user = db.query(User).filter(User.email == email).first()
#             if user is None:
#                 clear_auth_cookies(response)
#                 raise HTTPException(
#                     status_code=status.HTTP_401_UNAUTHORIZED,
#                     detail="User not found",
#                 )

#             # Create new tokens
#             create_tokens(user, db)
            
#             # Revoke old refresh token
#             db_token.revoked = True
#             db.commit()

#             return user

#         except Exception as e:
#             clear_auth_cookies(response)
#             raise HTTPException(
#                 status_code=status.HTTP_401_UNAUTHORIZED,
#                 detail=f"Authentication failed: {str(e)}",
#             )

#     # If we get here, no valid tokens were found
#     raise HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Authentication failed. Please log in again.",
#         headers={"WWW-Authenticate": "Bearer"},
#     ) 