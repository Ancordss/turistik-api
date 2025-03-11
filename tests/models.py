# models.py
from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, ARRAY, func
from sqlalchemy.orm import relationship
from .database import Base

class Program(Base):
    __tablename__ = "programs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, nullable=True)
    location = Column(String, nullable=True)
    start_date = Column(DateTime, nullable=True)
    status = Column(String, nullable=True)  # 'planning', 'ready', 'active'
    events = relationship("Event", back_populates="program")
    created_at = Column(DateTime, server_default=func.now(),nullable=True)
    # updated_at = Column(DateTime, onupdate=func.now(),nullable=True)

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    type = Column(String)  # 'running', 'swimming', 'cycling'
    distance = Column(Float)
    players = Column(Integer)
    categories = Column(ARRAY(String))  # ['Female', 'Male', 'Mix']
    program_id = Column(Integer, ForeignKey("programs.id"))
    program = relationship("Program", back_populates="events")
    created_at = Column(DateTime, server_default=func.now())
    # updated_at = Column(DateTime, onupdate=func.now())