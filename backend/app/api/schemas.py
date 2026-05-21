"""
Schémas Pydantic pour la validation et sérialisation des données
"""
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from uuid import UUID


# === USER SCHEMAS ===

class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    role: str = "user"


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    white_label_config: Optional[Dict[str, Any]] = None


class UserResponse(UserBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# === ORGANIZATION SCHEMAS ===

class OrganizationBase(BaseModel):
    name: str
    slug: Optional[str] = None


class OrganizationCreate(OrganizationBase):
    branding: Optional[Dict[str, Any]] = None


class OrganizationResponse(OrganizationBase):
    id: UUID
    plan: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# === DOCUMENT SCHEMAS ===

class DocumentBase(BaseModel):
    original_filename: str
    bank_detected: Optional[str] = None


class DocumentCreate(DocumentBase):
    file_key_s3: str
    file_size_bytes: int


class DocumentResponse(DocumentBase):
    id: UUID
    user_id: UUID
    org_id: Optional[UUID]
    file_key_s3: str
    processing_status: str
    ocr_applied: bool
    created_at: datetime
    expires_at: Optional[datetime]
    metadata: Optional[Dict[str, Any]]
    
    model_config = ConfigDict(from_attributes=True)


# === TRANSACTION SCHEMAS ===

class TransactionBase(BaseModel):
    transaction_date: date
    description: str
    amount_cents: int
    currency: str = "EUR"
    category: Optional[str] = None
    merchant_name: Optional[str] = None


class TransactionCreate(TransactionBase):
    document_id: UUID


class TransactionResponse(TransactionBase):
    id: UUID
    document_id: UUID
    debit_credit: Optional[str]
    category_confidence: Optional[float]
    payment_method: Optional[str]
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class TransactionExport(BaseModel):
    """Pour export CSV/Excel"""
    transaction_date: date
    value_date: Optional[date]
    description: str
    amount: float  # En euros pour l'export
    currency: str
    category: Optional[str]
    merchant_name: Optional[str]
    reference: Optional[str]


# === INTEGRATION SCHEMAS ===

class AccountingIntegrationBase(BaseModel):
    provider: str


class AccountingIntegrationCreate(AccountingIntegrationBase):
    access_token_encrypted: str
    company_id: Optional[str] = None


class AccountingIntegrationResponse(AccountingIntegrationBase):
    id: UUID
    user_id: UUID
    sync_enabled: bool
    last_sync_at: Optional[datetime]
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# === ANALYTICS SCHEMAS ===

class RecurringExpense(BaseModel):
    merchant: str
    amount_cents: int
    frequency: str  # daily, weekly, monthly, yearly
    next_expected_date: date
    confidence: float


class CashflowForecast(BaseModel):
    date: date
    balance_cents: int


class UserAnalyticsResponse(BaseModel):
    total_transactions: int
    total_income_cents: int
    total_expenses_cents: int
    recurring_expenses: Optional[List[RecurringExpense]] = None
    cashflow_forecast_30d: Optional[List[CashflowForecast]] = None
    last_updated: datetime


# === AUTH SCHEMAS ===

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[UUID] = None
    email: Optional[str] = None


# === API RESPONSE WRAPPER ===

class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None


class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    page_size: int
    has_next: bool
    has_prev: bool
