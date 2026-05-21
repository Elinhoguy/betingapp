"""
Modèles de données SQLAlchemy
"""
from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey, Text, Float, Date, JSON, CheckConstraint, Index
from sqlalchemy.dialects.postgresql import UUID, INET, TIMESTAMPTZ
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import uuid


class User(Base):
    """Table des utilisateurs"""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255))
    full_name = Column(String(255))
    role = Column(String(20), default='user')
    white_label_config = Column(JSON)
    created_at = Column(TIMESTAMPTZ, server_default=func.now())
    updated_at = Column(TIMESTAMPTZ, server_default=func.now(), onupdate=func.now())
    
    # Relations
    documents = relationship("Document", back_populates="user")
    organizations = relationship("OrganizationMember", back_populates="user")
    integrations = relationship("AccountingIntegration", back_populates="user")


class Organization(Base):
    """Table des organisations (pour white-label)"""
    __tablename__ = "organizations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True)
    branding = Column(JSON)
    plan = Column(String(20), default='free')
    stripe_customer_id = Column(String(255))
    created_at = Column(TIMESTAMPTZ, server_default=func.now())
    
    # Relations
    members = relationship("OrganizationMember", back_populates="organization")
    documents = relationship("Document", back_populates="organization")


class OrganizationMember(Base):
    """Table de liaison users-organizations"""
    __tablename__ = "organization_members"
    
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), primary_key=True)
    role = Column(String(20), default='member')
    
    # Relations
    user = relationship("User", back_populates="organizations")
    organization = relationship("Organization", back_populates="members")


class Document(Base):
    """Table des fichiers uploadés"""
    __tablename__ = "documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), index=True)
    original_filename = Column(String(500))
    file_key_s3 = Column(String(500), nullable=False)
    file_size_bytes = Column(Integer)
    bank_detected = Column(String(100))
    password_protected = Column(Boolean, default=False)
    ocr_applied = Column(Boolean, default=False)
    processing_status = Column(String(20), default='pending')
    created_at = Column(TIMESTAMPTZ, server_default=func.now())
    expires_at = Column(TIMESTAMPTZ)
    metadata = Column(JSON)
    
    # Relations
    user = relationship("User", back_populates="documents")
    organization = relationship("Organization", back_populates="documents")
    transactions = relationship("Transaction", back_populates="document", cascade="all, delete-orphan")


class Transaction(Base):
    """Table des transactions extraites"""
    __tablename__ = "transactions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    transaction_date = Column(Date, nullable=False)
    value_date = Column(Date)
    description = Column(Text, nullable=False)
    amount_cents = Column(Integer, nullable=False)
    currency = Column(String(3), default='EUR')
    debit_credit = Column(String(1))
    running_balance_cents = Column(Integer)
    category = Column(String(100), index=True)
    category_confidence = Column(Float)
    merchant_name = Column(String(255), index=True)
    payment_method = Column(String(50))
    reference = Column(String(255))
    created_at = Column(TIMESTAMPTZ, server_default=func.now())
    
    # Relations
    document = relationship("Document", back_populates="transactions")


class AccountingIntegration(Base):
    """Table des intégrations comptables"""
    __tablename__ = "accounting_integrations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    provider = Column(String(20), nullable=False)
    access_token_encrypted = Column(Text, nullable=False)
    refresh_token_encrypted = Column(Text)
    token_expires_at = Column(TIMESTAMPTZ)
    company_id = Column(String(255))
    sync_enabled = Column(Boolean, default=True)
    last_sync_at = Column(TIMESTAMPTZ)
    created_at = Column(TIMESTAMPTZ, server_default=func.now())
    
    # Relations
    user = relationship("User", back_populates="integrations")


class UserAnalytics(Base):
    """Table des analytics agrégées"""
    __tablename__ = "user_analytics"
    
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    total_transactions = Column(Integer, default=0)
    total_income_cents = Column(Integer, default=0)
    total_expenses_cents = Column(Integer, default=0)
    recurring_expenses = Column(JSON)
    cashflow_forecast_30d = Column(JSON)
    last_updated = Column(TIMESTAMPTZ, server_default=func.now())


class AuditLog(Base):
    """Table des logs d'audit"""
    __tablename__ = "audit_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), index=True)
    action = Column(String(100), nullable=False)
    resource_type = Column(String(50))
    resource_id = Column(UUID(as_uuid=True))
    ip_address = Column(INET)
    user_agent = Column(Text)
    created_at = Column(TIMESTAMPTZ, server_default=func.now(), index=True)
