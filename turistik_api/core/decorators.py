from functools import wraps
from typing import List, Union
from fastapi import HTTPException, status, Depends
from turistik_api.models.usermodel import User

def require_roles(allowed_roles: Union[str, List[str]]):
    """
    Decorator to check if the user has the required role(s) to access the endpoint.
    
    Args:
        allowed_roles: Single role string or list of role strings that are allowed to access the endpoint
    
    Usage:
        @router.get("/admin-only")
        @require_roles("admin")
        async def admin_endpoint(current_user: User = Depends(deps.get_current_user)):
            return {"message": "Hello Admin!"}
        
        @router.get("/managers")
        @require_roles(["admin", "manager"])
        async def manager_endpoint(current_user: User = Depends(deps.get_current_user)):
            return {"message": "Hello Manager!"}
    """
    if isinstance(allowed_roles, str):
        allowed_roles = [allowed_roles]
    
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            current_user = None
            
            # Find the current_user in the kwargs
            for value in kwargs.values():
                if isinstance(value, User):
                    current_user = value
                    break
            
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not authenticated"
                )
            
            # Get user's role name from the relationship
            if not current_user.user_role:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="User has no assigned role"
                )
            
            user_role = current_user.user_role.rol_name.lower()
            
            # Check if user's role is in allowed roles
            if user_role not in [role.lower() for role in allowed_roles]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="User does not have the required role to access this endpoint"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator 