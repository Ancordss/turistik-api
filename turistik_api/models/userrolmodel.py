from sqlalchemy import Column, String, Boolean, Integer, DateTime
from sqlalchemy.orm import relationship
from turistik_api.core.database import Base


class UserRole(Base):
    __tablename__ = "user_role"
    
    user_rol_id = Column(Integer, primary_key=True, index=True)
    rol_name = Column(String, unique=True, index=True, nullable=False)
    
    date_created = Column(DateTime, nullable=False)
    date_deleted = Column(DateTime, nullable=True)
    created_by = Column(String, nullable=False)
    updated_by = Column(String, nullable=False)
    is_deleted = Column(Boolean, default=False)
    
    # Relationships
    users = relationship("User", back_populates="user_role")
    