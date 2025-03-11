from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status, Response, Cookie
from typing import Optional
from jose import JWTError, jwt
from datetime import datetime

from turistik_api.core.config import settings
from turistik_api.core.security import create_tokens, clear_auth_cookies
from turistik_api.models.usermodel import User
from turistik_api.models.tokenmodel import RefreshToken
from turistik_api.api import db_deps


async def get_current_user(
    response: Response,
    db: Session = Depends(db_deps.get_db),
    access_token: Optional[str] = Cookie(None),
    refresh_token: Optional[str] = Cookie(None)
) -> User:
    """
    Get the current user based on JWT token from cookies.
    """
    # Improved debug information
    print(f"Access token present: {access_token is not None}")
    print(f"Refresh token present: {refresh_token is not None}")
    
    if not access_token and not refresh_token:
        print("No tokens found in cookies!")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated. Please log in.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Try access token first
    if access_token:
        try:
            print(f"Attempting to decode access token")
            payload = jwt.decode(
                access_token, 
                settings.SECRET_KEY, 
                algorithms=[settings.ALGORITHM]
            )
            print(f"Access token payload: {payload}")
            
            if payload.get("type") != "access":
                print(f"Invalid token type: {payload.get('type')}")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token type",
                )
                
            # Get user ID from token subject
            user_id = payload.get("sub")
            if user_id is None:
                print("No subject (user_id) in token payload")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token payload",
                )
                
            # Try to convert user_id to int if it's a string
            try:
                if isinstance(user_id, str):
                    user_id = int(user_id)
            except ValueError:
                # If it's not a valid integer, try to find by email instead
                user = db.query(User).filter(User.email == user_id).first()
                if not user:
                    print(f"User with identifier {user_id} not found")
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="User not found",
                    )
                return user
                
            # Find user by ID
            user = db.query(User).filter(User.user_id == user_id).first()
            if user is None:
                print(f"User with ID {user_id} not found")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found",
                )
                
            print(f"Successfully authenticated user: {user.email}")
            return user
            
        except JWTError as e:
            # More detailed error logging
            print(f"JWT Error with access token: {str(e)}")
            # Continue to refresh token
            pass

    # Try refresh token
    if refresh_token:
        try:
            # Verify refresh token in database
            db_token = db.query(RefreshToken).filter(
                RefreshToken.token == refresh_token,
                RefreshToken.revoked == False,
                RefreshToken.expires_at > datetime.utcnow()
            ).first()
            
            if not db_token:
                clear_auth_cookies(response)
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or expired refresh token",
                )

            # Decode refresh token
            try:
                payload = jwt.decode(
                    refresh_token,
                    settings.SECRET_KEY,
                    algorithms=[settings.ALGORITHM]
                )
            except JWTError:
                clear_auth_cookies(response)
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid refresh token format",
                )

            email = payload.get("sub")
            if not email:
                clear_auth_cookies(response)
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid refresh token payload",
                )

            user = db.query(User).filter(User.user_id == user_id).first()
            if user is None:
                clear_auth_cookies(response)
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found",
                )

            # Create new tokens
            create_tokens(str(user.user_id), response, db)
            
            # Revoke old refresh token
            db_token.revoked = True
            db.commit()

            return user

        except Exception as e:
            clear_auth_cookies(response)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Authentication failed: {str(e)}",
            )

    # If we get here, no valid tokens were found
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication failed. Please log in again.",
        headers={"WWW-Authenticate": "Bearer"},
    ) 
# Optional: Add a dependency for getting current active user
async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user