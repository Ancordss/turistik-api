from sqlalchemy import Column, String, Boolean, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from turistik_api.core.database import Base
from passlib.context import CryptContext
from datetime import datetime

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class User(Base):
    __tablename__ = "users"
    
    # Primary key
    user_id = Column(Integer, primary_key=True, index=True)
    
    # Basic information
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    
    # Foreign keys and relationships
    user_rol_id = Column(Integer, ForeignKey("user_role.user_rol_id"), nullable=False)
    user_status_id = Column(Integer, ForeignKey("user_status.user_status_id"), nullable=False)
    
    # Audit fields
    date_created = Column(DateTime, nullable=False, default=datetime.utcnow)
    date_deleted = Column(DateTime, nullable=True)
    created_by = Column(String, nullable=False)
    updated_by = Column(String, nullable=False)
    is_deleted = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    refresh_tokens = relationship("RefreshToken", back_populates="user")
    user_role = relationship("UserRole", back_populates="users")
    user_status = relationship("UserStatus", back_populates="users")
    
    def verify_password(self, password):
        return pwd_context.verify(password, self.hashed_password)

    @staticmethod
    def get_password_hash(password: str) -> str:
        return pwd_context.hash(password) 