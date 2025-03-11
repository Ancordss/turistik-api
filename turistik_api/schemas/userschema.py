from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

# Role schemas
class UserRoleBase(BaseModel):
    rol_name: str

    class Config:
        from_attributes = True

class UserRoleCreate(UserRoleBase):
    pass

class UserRoleUpdate(BaseModel):
    rol_name: Optional[str] = None

class UserRole(UserRoleBase):
    user_rol_id: int
    date_created: datetime
    date_deleted: Optional[datetime] = None
    created_by: str
    updated_by: str
    is_deleted: bool

    class Config:
        from_attributes = True

# Status schemas
class UserStatusBase(BaseModel):
    user_status_name: str

    class Config:
        from_attributes = True

class UserStatusCreate(UserStatusBase):
    pass

class UserStatusUpdate(BaseModel):
    user_status_name: Optional[str] = None

class UserStatus(UserStatusBase):
    user_status_id: int
    date_created: datetime
    date_deleted: Optional[datetime] = None
    created_by: str
    updated_by: str
    is_deleted: bool

    class Config:
        from_attributes = True

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    name: str
    user_rol_id: int
    user_status_id: int

class UserCreate(UserBase):
    password: str
    created_by: str
    updated_by: str

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    name: Optional[str] = None
    password: Optional[str] = None
    user_rol_id: Optional[int] = None
    user_status_id: Optional[int] = None
    updated_by: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(UserBase):
    user_id: int
    date_created: datetime
    date_deleted: Optional[datetime] = None
    created_by: str
    updated_by: str
    is_deleted: bool
    is_active: bool
    user_role: Optional[UserRoleBase] = None
    user_status: Optional[UserStatusBase] = None

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str 