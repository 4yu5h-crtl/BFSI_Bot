from sqlalchemy import Column, Integer, String, Text, Date, Float, TIMESTAMP, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

# ----------------------------------------
# CUSTOMERS TABLE
# ----------------------------------------
class Customer(Base):
    __tablename__ = "crm_server"

    customer_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    phone = Column(String(15), unique=True, index=True)
    email = Column(String(100))
    name = Column(String(100))
    pan = Column(String(20), unique=True, index=True)
    salary = Column(Integer)
    address = Column(Text)
    active_loan_balance = Column(Integer, default=0)
    existing_emi = Column(Integer, default=0)  # Monthly EMI for existing loans
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    dob = Column(Date)

# ----------------------------------------
# CREDIT BUREAU TABLE
# ----------------------------------------
class CreditBureau(Base):
    __tablename__ = "credit_bureau"

    pan = Column(String(20), primary_key=True)
    credit_score = Column(Integer)
    delinquencies = Column(Integer, default=0)
    last_updated = Column(TIMESTAMP, default=datetime.utcnow)
    dob = Column(Date)

# ----------------------------------------
# OFFER MART TABLE
# ----------------------------------------
class OfferMart(Base):
    __tablename__ = "offer_mart"

    offer_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer_id = Column(Integer, ForeignKey('crm_server.customer_id'), nullable=True)
    pan = Column(String(20), ForeignKey('credit_bureau.pan'), nullable=True)
    credit_score = Column(Integer)
    preapproved_limit = Column(Integer)
    offered_amount = Column(Integer)
    interest_rate = Column(Float)
    tenure_months = Column(Integer)
    emi_amount = Column(Integer)  # Calculated EMI
    offer_validity = Column(Date)
    offer_type = Column(String(50))  # INSTANT_APPROVAL, CONDITIONAL, REJECTED, APPROVED
    status = Column(String(20), default='ACTIVE')  # ACTIVE, EXPIRED, ACCEPTED, REJECTED
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

# ----------------------------------------
# SESSIONS TABLE
# ----------------------------------------
class Session(Base):
    __tablename__ = "sessions"
    
    session_id = Column(String(50), primary_key=True)
    customer_id = Column(Integer, ForeignKey('crm_server.customer_id'), nullable=True)  # Nullable until customer is identified
    current_stage = Column(String(50), default='ONBOARDING')  # ONBOARDING, VERIFICATION, UNDERWRITING, OFFER_PRESENTATION, NEGOTIATION, COMPLETED
    active_offer_id = Column(Integer, ForeignKey('offer_mart.offer_id'), nullable=True)
    pending_action = Column(String(100), nullable=True)  # e.g., "AWAITING_SALARY_SLIP", "AWAITING_ACCEPTANCE"
    conversation_history = Column(JSON, default=list)  # List of message objects
    session_metadata = Column(JSON, default=dict)  # Additional session data (renamed from 'metadata' to avoid SQLAlchemy conflict)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

# ----------------------------------------
# UPLOADED DOCUMENTS TABLE
# ----------------------------------------
class UploadedDocument(Base):
    __tablename__ = "uploaded_documents"
    
    document_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer_id = Column(Integer, ForeignKey('crm_server.customer_id'), nullable=True)
    session_id = Column(String(50), ForeignKey('sessions.session_id'), nullable=True)
    document_type = Column(String(50))  # SALARY_SLIP, BANK_STATEMENT, etc.
    file_name = Column(String(255))
    file_path = Column(String(255))
    uploaded_at = Column(TIMESTAMP, default=datetime.utcnow)

# ----------------------------------------
# SANCTION LETTERS TABLE
# ----------------------------------------
class SanctionLetter(Base):
    __tablename__ = "sanction_letters"
    
    letter_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    offer_id = Column(Integer, ForeignKey('offer_mart.offer_id'))
    customer_id = Column(Integer, ForeignKey('crm_server.customer_id'))
    file_name = Column(String(255))
    file_path = Column(String(255))
    generated_at = Column(TIMESTAMP, default=datetime.utcnow)
