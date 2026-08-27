import datetime
from sqlalchemy import (
    Column, Integer, String, Text, ForeignKey, DateTime, Boolean, Index
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class LegalSource(Base):
    __tablename__ = "legal_sources"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    authority = Column(String(255), nullable=False, default="Government of India")
    jurisdiction = Column(String(100), nullable=False, default="India")
    document_type = Column(String(100), nullable=False, default="Central Act")
    base_url = Column(String(500), nullable=True)
    last_checked = Column(DateTime, default=datetime.datetime.utcnow)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    
    acts = relationship("LegalAct", back_populates="source", cascade="all, delete-orphan")

class LegalAct(Base):
    __tablename__ = "legal_acts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    source_id = Column(Integer, ForeignKey("legal_sources.id"), nullable=False)
    title = Column(String(500), nullable=False)
    act_number = Column(String(100), nullable=True)
    act_year = Column(Integer, nullable=True)
    enactment_date = Column(String(100), nullable=True)
    effective_date = Column(String(100), nullable=True)
    ministry = Column(String(255), nullable=True)
    status = Column(String(50), nullable=False, default="active")
    short_description = Column(Text, nullable=True)
    source_url = Column(String(500), nullable=True)
    content_hash = Column(String(64), nullable=True, index=True)
    last_verified = Column(DateTime, default=datetime.datetime.utcnow)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    source = relationship("LegalSource", back_populates="acts")
    sections = relationship("LegalSection", back_populates="act", cascade="all, delete-orphan")
    rules = relationship("LegalRule", back_populates="act", cascade="all, delete-orphan")
    notifications = relationship("LegalNotification", back_populates="act", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_legal_acts_title", "title"),
    )

class LegalSection(Base):
    __tablename__ = "legal_sections"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    act_id = Column(Integer, ForeignKey("legal_acts.id"), nullable=False)
    section_number = Column(String(50), nullable=False)
    section_title = Column(String(500), nullable=False)
    section_text = Column(Text, nullable=False)
    chapter = Column(String(100), nullable=True)
    chapter_title = Column(String(500), nullable=True)
    status = Column(String(50), nullable=False, default="active")
    source_url = Column(String(500), nullable=True)
    effective_date = Column(String(100), nullable=True)
    last_checked = Column(DateTime, default=datetime.datetime.utcnow)
    content_hash = Column(String(64), nullable=True, index=True)
    penalties_summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    act = relationship("LegalAct", back_populates="sections")

    __table_args__ = (
        Index("ix_legal_sections_act_section", "act_id", "section_number"),
        Index("ix_legal_sections_section_num", "section_number"),
    )

class LegalRule(Base):
    __tablename__ = "legal_rules"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    act_id = Column(Integer, ForeignKey("legal_acts.id"), nullable=False)
    rule_number = Column(String(50), nullable=False)
    rule_title = Column(String(500), nullable=False)
    rule_text = Column(Text, nullable=False)
    gazette_reference = Column(String(255), nullable=True)
    status = Column(String(50), nullable=False, default="active")
    effective_date = Column(String(100), nullable=True)
    source_url = Column(String(500), nullable=True)
    content_hash = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    act = relationship("LegalAct", back_populates="rules")

class LegalNotification(Base):
    __tablename__ = "legal_notifications"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    act_id = Column(Integer, ForeignKey("legal_acts.id"), nullable=False)
    notification_number = Column(String(100), nullable=False)
    title = Column(String(500), nullable=False)
    text = Column(Text, nullable=False)
    issue_date = Column(String(100), nullable=True)
    effective_date = Column(String(100), nullable=True)
    issuing_authority = Column(String(255), nullable=True)
    source_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    act = relationship("LegalAct", back_populates="notifications")
