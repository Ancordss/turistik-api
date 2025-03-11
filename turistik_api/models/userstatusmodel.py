from sqlalchemy import Column, String, Boolean, Integer, DateTime
from sqlalchemy.orm import relationship
from turistik_api.core.database import Base

class UserStatus(Base):
    __tablename__ = "user_status"
    
    # Primary key
    user_status_id = Column(Integer, primary_key=True, index=True)
    # Status name field
    user_status_name = Column(String, unique=True, index=True, nullable=False)
    
    # Audit fields
    #add defauult now()
    date_created = Column(DateTime, nullable=False)
    date_deleted = Column(DateTime, nullable=True)
    created_by = Column(String, nullable=False)
    updated_by = Column(String, nullable=False)
    is_deleted = Column(Boolean, default=False)
    
    # Relationships
    users = relationship("User", back_populates="user_status")
