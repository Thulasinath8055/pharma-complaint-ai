"""
Pydantic schemas for request validation and response serialization.
These define the 'shape' of data going in and out of the API.
"""

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


# ==================== BASE SCHEMA ====================
class ComplaintBase(BaseModel):
    """
    Shared fields between creation and response.
    Every field is Optional because the AI might populate them incrementally.
    """
    complaint_source: Optional[str] = None
    customer_name: Optional[str] = None
    
    product_name: Optional[str] = None
    product_strength: Optional[str] = None
    batch_lot_number: Optional[str] = None
    manufacturing_date: Optional[date] = None
    expiry_date: Optional[date] = None
    quantity_affected: Optional[float] = None
    quantity_unit: Optional[str] = Field(default="kg", description="Unit of measurement")
    
    complaint_type: Optional[str] = None
    complaint_date: Optional[date] = None
    detailed_description: Optional[str] = None
    
    initial_severity: Optional[str] = None
    priority: Optional[str] = None


# ==================== CREATE SCHEMA ====================
class ComplaintCreate(ComplaintBase):
    """
    Used when creating a new complaint.
    Inherits all fields from ComplaintBase.
    The AI agent populates these from natural language or PDF.
    """
    # AI-generated fields can also be provided during creation
    ai_severity_classification: Optional[str] = None
    ai_suggested_action: Optional[str] = None
    ai_risk_summary: Optional[str] = None
    ai_confidence_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    
    # The raw text/email/PDF content that led to this complaint
    source_text: Optional[str] = None


# ==================== UPDATE SCHEMA ====================
class ComplaintUpdate(BaseModel):
    """
    Used for PATCH updates (partial updates).
    ALL fields are optional because we might update just one field
    (e.g., "sorry, the batch number is BMX24602").
    """
    complaint_source: Optional[str] = None
    customer_name: Optional[str] = None
    product_name: Optional[str] = None
    product_strength: Optional[str] = None
    batch_lot_number: Optional[str] = None
    manufacturing_date: Optional[date] = None
    expiry_date: Optional[date] = None
    quantity_affected: Optional[float] = None
    quantity_unit: Optional[str] = None
    complaint_type: Optional[str] = None
    complaint_date: Optional[date] = None
    detailed_description: Optional[str] = None
    initial_severity: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    
    # AI fields can also be updated
    ai_severity_classification: Optional[str] = None
    ai_suggested_action: Optional[str] = None
    ai_risk_summary: Optional[str] = None
    ai_confidence_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)


# ==================== RESPONSE SCHEMA ====================
class ComplaintResponse(ComplaintBase):
    """
    Used when returning a complaint to the frontend.
    Includes database-generated fields: id, timestamps, status, AI assessment.
    """
    model_config = ConfigDict(from_attributes=True)
    # Pydantic v2 syntax: tells Pydantic to read from ORM object attributes
    
    id: int
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # AI Co-pilot fields
    ai_severity_classification: Optional[str] = None
    ai_suggested_action: Optional[str] = None
    ai_risk_summary: Optional[str] = None
    ai_confidence_score: Optional[float] = None
    
    source_text: Optional[str] = None


# ==================== AI CHAT SCHEMAS ====================
class ChatMessage(BaseModel):
    """A single message in the AI chat conversation."""
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str


class ChatRequest(BaseModel):
    """
    Request from frontend to AI assistant.
    Contains the user's message and optional complaint context.
    """
    message: str = Field(..., min_length=1, description="User's natural language message")
    complaint_id: Optional[int] = Field(
        default=None,
        description="If updating an existing complaint, its ID"
    )
    current_complaint: Optional[ComplaintBase] = Field(
        default=None,
        description="Current state of the complaint form (for context)"
    )


class ChatResponse(BaseModel):
    """Response from AI assistant back to frontend."""
    reply: str
    extracted_complaint: Optional[ComplaintCreate] = None
    saved_complaint: Optional[ComplaintResponse]
    updated_complaint: Optional[ComplaintResponse] = None
    complaint_id: Optional[int] = None
    action: str = Field(default="none", description="none | create | update | extract")
