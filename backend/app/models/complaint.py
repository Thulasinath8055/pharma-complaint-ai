"""
SQLAlchemy ORM models for the complaint system.
These classes define the actual database tables.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Date, Float, Enum
from sqlalchemy.sql import func
import enum

from app.db.base import Base


class SeverityLevel(str, enum.Enum):
    """Enum for complaint severity. Stored as VARCHAR in DB."""
    MINOR = "Minor"
    MAJOR = "Major"
    CRITICAL = "Critical"


class PriorityLevel(str, enum.Enum):
    """Enum for complaint priority. Stored as VARCHAR in DB."""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    URGENT = "Urgent"


class ComplaintStatus(str, enum.Enum):
    """Enum for complaint lifecycle status."""
    PENDING_TRIAGE = "Pending Triage"
    UNDER_INVESTIGATION = "Under Investigation"
    RESOLVED = "Resolved"
    CLOSED = "Closed"


class Complaint(Base):
    """
    Main complaint table.
    Maps 1:1 to the 'Log Customer Complaint' form on the left side of the UI.
    """
    __tablename__ = "complaints"

    # Primary key: auto-incrementing integer
    id = Column(Integer, primary_key=True, index=True)
    
    # Timestamp: automatically set by database when row is created
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Timestamp: automatically updated on every modification
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # === SECTION 1: ORIGIN & CUSTOMER DETAILS ===
    complaint_source = Column(String(255), nullable=True, index=True)
    customer_name = Column(String(255), nullable=True)
    
    # === SECTION 2: PRODUCT & BATCH IDENTIFICATION ===
    product_name = Column(String(255), nullable=True, index=True)
    product_strength = Column(String(100), nullable=True)  # e.g., "500 mg", "IP/BP"
    batch_lot_number = Column(String(100), nullable=True, index=True)
    manufacturing_date = Column(Date, nullable=True)
    expiry_date = Column(Date, nullable=True)
    quantity_affected = Column(Float, nullable=True)
    quantity_unit = Column(String(50), nullable=True, default="kg")  # kg, capsules, drums, etc.
    
    # === SECTION 3: COMPLAINT DETAILS ===
    complaint_type = Column(String(100), nullable=True)
    complaint_date = Column(Date, nullable=True)
    detailed_description = Column(Text, nullable=True)
    
    # === SECTION 4: INITIAL ASSESSMENT & PRIORITY ===
    initial_severity = Column(Enum(SeverityLevel), nullable=True)
    priority = Column(Enum(PriorityLevel), nullable=True)
    status = Column(
        Enum(ComplaintStatus),
        nullable=False,
        default=ComplaintStatus.PENDING_TRIAGE
    )
    
    # === AI CO-PILOT RISK ASSESSMENT ===
    # These fields are populated by the AI agent, not the user directly
    ai_severity_classification = Column(String(50), nullable=True)
    ai_suggested_action = Column(Text, nullable=True)
    ai_risk_summary = Column(Text, nullable=True)
    ai_confidence_score = Column(Float, nullable=True)  # 0.0 to 1.0
    
    # Raw text that was used to generate this complaint (for audit trail)
    source_text = Column(Text, nullable=True)
    
    def __repr__(self) -> str:
        return f"<Complaint(id={self.id}, product={self.product_name}, status={self.status})>"