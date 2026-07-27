"""
Pydantic schemas specifically for LLM structured output.
These define EXACTLY what we want the LLM to return in JSON.
"""

from typing import Optional
from pydantic import BaseModel, Field


class ComplaintExtraction(BaseModel):
    """
    Schema for the LLM to fill when extracting complaint details.
    Every field has a description — the LLM reads these as instructions.
    """
    complaint_source: Optional[str] = Field(
        default=None,
        description="Where the complaint originated, e.g., 'Apollo Pharmacy', 'Email from distributor', 'Customer hotline'"
    )
    customer_name: Optional[str] = Field(
        default=None,
        description="Name of the customer or organization reporting the complaint"
    )
    product_name: Optional[str] = Field(
        default=None,
        description="Full name of the pharmaceutical product, e.g., 'Amoxicillin Capsules', 'Metformin Hydrochloride API'"
    )
    product_strength: Optional[str] = Field(
        default=None,
        description="Strength, dosage, or grade, e.g., '500 mg', '250 mg', 'IP/BP', 'USP'"
    )
    batch_lot_number: Optional[str] = Field(
        default=None,
        description="Exact batch or lot number. Preserve original casing, e.g., 'AMX240501', 'MFH260712A'"
    )
    manufacturing_date: Optional[str] = Field(
        default=None,
        description="Manufacturing date in YYYY-MM-DD format. If only month/year given, use first day of month."
    )
    expiry_date: Optional[str] = Field(
        default=None,
        description="Expiry date in YYYY-MM-DD format. If only month/year given, use last day of month."
    )
    quantity_affected: Optional[float] = Field(
        default=None,
        description="Numeric quantity affected, e.g., 48, 50, 1000"
    )
    quantity_unit: Optional[str] = Field(
        default=None,
        description="Unit of measurement: capsules, kg, drums, tablets, bottles, vials, liters, etc."
    )
    complaint_type: Optional[str] = Field(
        default=None,
        description="Category of complaint, e.g., 'Discolored capsules', 'Foreign particle', 'Labeling error', 'Missing tablets'"
    )
    complaint_date: Optional[str] = Field(
        default=None,
        description="Date the complaint was received in YYYY-MM-DD format"
    )
    detailed_description: Optional[str] = Field(
        default=None,
        description="Full, detailed description of the complaint issue"
    )


class RiskAssessment(BaseModel):
    """
    Schema for AI co-pilot risk assessment.
    The LLM uses pharmaceutical QA domain knowledge to fill this.
    """
    severity_classification: str = Field(
        description="One of: Minor, Major, Critical",
        pattern="^(Minor|Major|Critical)$"
    )
    suggested_action: str = Field(
        description="Specific recommended next steps, e.g., 'Route to QA investigation and issue replacement'"
    )
    risk_summary: str = Field(
        description="2-3 sentence professional risk analysis explaining WHY this severity was chosen"
    )
    confidence_score: float = Field(
        description="Confidence in this assessment from 0.0 to 1.0",
        ge=0.0,
        le=1.0
    )


class IntentClassification(BaseModel):
    """
    Simple schema for intent classification.
    Using structured output is more reliable than parsing free text.
    """
    intent: str = Field(
        description="One of: create_complaint, update_complaint, extract_document, general_chat",
        pattern="^(create_complaint|update_complaint|extract_document|general_chat)$"
    )
    mentioned_complaint_id: Optional[int] = Field(
        default=None,
        description="If the user references an existing complaint by ID or number, extract it here"
    )