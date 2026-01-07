from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, JSON
from datetime import datetime
from app.database import Base

# Base = declarative_base() # Moved to database.py

class FAQEntry(Base):
    __tablename__ = "faq_entries"
    
    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    category = Column(String, nullable=True)
    tags = Column(String, nullable=True) # Comma separated tags
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Ticket(Base):
    __tablename__ = "tickets"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_email = Column(String, nullable=False)
    employee_name = Column(String, nullable=True)
    question = Column(Text, nullable=False)
    status = Column(String, default="open") # open, resolved
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    resolved_answer = Column(Text, nullable=True)

class Interaction(Base):
    __tablename__ = "interactions"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_email = Column(String, nullable=True)
    question = Column(Text, nullable=False)
    faq_id = Column(Integer, nullable=True)
    similarity = Column(Float, nullable=True)
    result_type = Column(String, nullable=False) # answer, clarify, escalated
    created_at = Column(DateTime, default=datetime.utcnow)

class Feedback(Base):
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, nullable=False)
    helpful = Column(Boolean, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
