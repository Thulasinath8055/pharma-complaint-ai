"""
LangGraph Agent for Pharmaceutical Complaint Intake.
This is a stateful multi-step AI agent that:
1. Classifies user intent
2. Extracts structured complaint data
3. Assesses risk using domain knowledge
4. Persists to database
5. Generates a natural language response
"""

from datetime import datetime
import re
from typing import Optional, TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.llm import get_llm, get_llm_for_chat
from app.agents.schemas import ComplaintExtraction, RiskAssessment, IntentClassification
from app.agents.prompts import (
    EXTRACTION_SYSTEM_PROMPT,
    RISK_ASSESSMENT_SYSTEM_PROMPT,
    INTENT_CLASSIFICATION_PROMPT,
)
from app.schemas.complaint import ComplaintCreate, ComplaintUpdate
from app.services import complaint_service
from app.models.complaint import Complaint


# ==================== LANGGRAPH STATE ====================
class AgentState(TypedDict):
    """
    The shared state object that flows through every node in the graph.
    Each node reads from state, does work, and returns a dict of updates.
    LangGraph merges these updates into the existing state.
    """
    # Chat history (reducer automatically appends new messages)
    messages: Annotated[list[BaseMessage], add_messages]
    
    # Database session (injected from FastAPI endpoint)
    db: AsyncSession
    
    # User's current input
    user_input: str
    
    # Extracted text from uploaded document (if any)
    document_text: Optional[str]
    
    # Existing complaint ID (for updates)
    complaint_id: Optional[int]

    # Existing complaint form payload (for updates)
    current_complaint: Optional[dict]
    
    # Classified intent
    intent: Optional[str]
    
    # Structured data extracted by LLM
    extracted_complaint: Optional[dict]
    
    # Risk assessment from LLM
    risk_assessment: Optional[dict]
    
    # Result after database operation
    db_result: Optional[Complaint]
    
    # Final message to send to user
    final_response: str
    
    # Action type for frontend state management
    action: str  # "create" | "update" | "extract" | "none"


def _looks_like_new_complaint(text: str) -> bool:
    """
    Lightweight heuristic fallback for short complaint reports.
    This keeps obvious structured reports from being routed to general chat
    if the classifier is uncertain.
    """
    lowered = text.lower()
    complaint_signals = [
        "complaint",
        "batch",
        "lot",
        "product",
        "capsule",
        "tablet",
        "vial",
        "discolored",
        "contamination",
        "foreign particle",
        "quality defect",
    ]
    signal_count = sum(1 for signal in complaint_signals if signal in lowered)
    has_quantity = bool(re.search(r"\b\d+\s*(capsules?|tablets?|vials?|kg|g|mg|bottles?)\b", lowered))
    has_batch = bool(re.search(r"\b(batch|lot)( number)?\s*[:#]?\s*[a-z0-9\-]+\b", lowered))
    return signal_count >= 3 and has_batch and (has_quantity or "product" in lowered)


def _fallback_intent(text: str) -> str:
    if _looks_like_new_complaint(text):
        return "create_complaint"
    return "general_chat"


def _looks_like_correction(text: str) -> bool:
    lowered = text.lower()
    correction_markers = [
        "sorry",
        "actually",
        "correction",
        "correct",
        "update",
        "instead",
        "change",
        "replace",
    ]
    return any(marker in lowered for marker in correction_markers) or "not " in lowered


def _extract_explicit_correction(text: str) -> dict:
    """
    Extract a small set of correction patterns without relying on the LLM.
    This is especially useful for short follow-ups like:
    'Sorry, the batch number is BMX24602'
    """
    lowered = text.lower()
    correction: dict = {}

    batch_match = re.search(
        r"\b(?:batch number|batch|lot number|lot)\s*(?:is|was|=|:)?\s*([A-Z0-9\-]+)\b",
        text,
        re.IGNORECASE,
    )
    if batch_match:
        correction["batch_lot_number"] = batch_match.group(1).strip()

    product_match = re.search(
        r"\b(?:product|product name)\s*(?:is|was|=|:)?\s*(.+)$",
        text,
        re.IGNORECASE,
    )
    if product_match:
        correction["product_name"] = product_match.group(1).strip().rstrip(".")

    quantity_match = re.search(
        r"\b(?:quantity|qty|amount)\s*(?:is|was|=|:)?\s*(\d+(?:\.\d+)?)\s*(capsules?|tablets?|vials?|bottles?|packs?|sachets?|drums?|kg|g|mg|liters?|units?)?\b",
        text,
        re.IGNORECASE,
    )
    if quantity_match:
        correction["quantity_affected"] = float(quantity_match.group(1))
        unit = quantity_match.group(2)
        if unit:
          correction["quantity_unit"] = unit.lower()

    if not correction and _looks_like_correction(lowered):
        correction["detailed_description"] = text

    return correction


def _fallback_extraction(text: str) -> dict:
    """
    Best-effort extraction for complaint-style messages when the LLM
    structured output fails or returns empty values.
    """
    product_name = None
    product_strength = None
    batch_lot_number = None
    quantity_affected = None
    quantity_unit = None
    complaint_type = None
    complaint_source = None

    source_match = re.search(r"^([A-Z][A-Za-z0-9 &.-]+?)\s+reported\b", text)
    if source_match:
        complaint_source = source_match.group(1).strip()

    batch_match = re.search(r"\b(?:batch|lot)\s*(?:number)?\s*[:#]?\s*([A-Z0-9\-]+)\b", text, re.IGNORECASE)
    if batch_match:
        batch_lot_number = batch_match.group(1).strip()

    quantity_patterns = [
        r"\b(?:affected\s+quantity|quantity\s+affected|total\s+quantity\s+affected|qty)\s*(?:is|was|of|:)?\s*(\d+(?:\.\d+)?)\s*(capsules?|tablets?|vials?|bottles?|packs?|sachets?|drums?|kg|g|mg)\b",
        r"\b(\d+(?:\.\d+)?)\s*(capsules?|tablets?|vials?|bottles?|packs?|sachets?|drums?|kg|g|mg)\s*(?:affected|in\s+stock|missing|damaged)\b",
    ]
    for pattern in quantity_patterns:
        quantity_match = re.search(pattern, text, re.IGNORECASE)
        if quantity_match:
            quantity_affected = float(quantity_match.group(1))
            quantity_unit = quantity_match.group(2).lower()
            break

    complaint_match = re.search(
        r"\b(?:reported\s+)?(.+?)\s+(?:in|for|with)\s+(.+?)\s+(?:batch|lot)\b",
        text,
        re.IGNORECASE,
    )
    if complaint_match:
        complaint_type = complaint_match.group(1).strip().rstrip(".")
        product_bits = complaint_match.group(2).strip().rstrip(".")
        strength_match = re.search(r"(.+?)\s+(\d+(?:\.\d+)?\s*(?:mg|g|mcg|ml|iu))$", product_bits, re.IGNORECASE)
        if strength_match:
            product_name = strength_match.group(1).strip()
            product_strength = strength_match.group(2).strip()
        else:
            product_name = product_bits

    return {
        "complaint_source": complaint_source,
        "product_name": product_name,
        "product_strength": product_strength,
        "batch_lot_number": batch_lot_number,
        "quantity_affected": quantity_affected,
        "quantity_unit": quantity_unit,
        "complaint_type": complaint_type,
        "detailed_description": text,
    }


def _coerce_dict(value):
    """
    Convert Pydantic models or ORM objects to plain dictionaries when needed.
    This keeps the graph resilient if a node receives mixed object types.
    """
    if value is None:
        return None
    if isinstance(value, dict):
        return value
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if hasattr(value, "__dict__"):
        return {k: v for k, v in vars(value).items() if not k.startswith("_")}
    return value


def _structured_result_to_dict(value):
    """
    Normalize structured LLM output to a plain dictionary.
    LangChain/Groq can return either a Pydantic model or a raw dict depending
    on the model and structured-output path.
    """
    coerced = _coerce_dict(value)
    return coerced if isinstance(coerced, dict) else {}


def _build_ai_fields(risk: Optional[dict]) -> dict:
    risk = _coerce_dict(risk) or {}
    return {
        "ai_severity_classification": risk.get("severity_classification") or "Major",
        "ai_suggested_action": risk.get("suggested_action") or "Route to QA investigation",
        "ai_risk_summary": risk.get("risk_summary")
        or "Quality defect reported; route to QA for investigation and containment review.",
        "ai_confidence_score": risk.get("confidence_score") if risk.get("confidence_score") is not None else 0.8,
    }


def _merge_update_payload(state: AgentState, extracted: dict) -> dict:
    """
    Preserve the current complaint values and only overwrite explicitly corrected fields.
    """
    merged = dict(_coerce_dict(state.get("current_complaint")) or {})
    for key, value in extracted.items():
        if value is not None:
            merged[key] = value
    merged.update(_build_ai_fields(_coerce_dict(state.get("risk_assessment"))))
    merged["source_text"] = state.get("document_text") or state["user_input"]
    return merged


def _merge_extraction_with_current(state: AgentState, extracted: dict, source_text: str) -> dict:
    """
    Update flows should preserve existing complaint values and only patch fields
    that are explicitly corrected in the message.
    """
    current = _coerce_dict(state.get("current_complaint")) or {}
    merged = dict(current)
    for key, value in extracted.items():
        if value is not None:
            merged[key] = value
    merged["detailed_description"] = source_text
    return merged


# ==================== NODE 1: INTENT CLASSIFICATION ====================
async def classify_intent(state: AgentState) -> dict:
    """
    Node 1: Determines what the user wants.
    Uses structured output for reliability.
    """
    llm = get_llm(temperature=0.0)  # Zero temperature for classification consistency
    structured_llm = llm.with_structured_output(IntentClassification)
    
    current_context = _coerce_dict(state.get("current_complaint"))
    context_text = ""
    if current_context:
        context_lines = [
            "Current complaint context:",
            *(f"{k}: {v}" for k, v in current_context.items() if v is not None),
        ]
        context_text = "\n".join(context_lines)

    messages = [
        SystemMessage(content=INTENT_CLASSIFICATION_PROMPT),
        HumanMessage(content=f"{context_text}\n\nUser message:\n{state['user_input']}".strip()),
    ]
    
    try:
        result: IntentClassification = await structured_llm.ainvoke(messages)
        intent = result.intent
        complaint_id = result.mentioned_complaint_id
    except Exception as e:
        # Fallback: if structured output fails, use a heuristic classifier.
        intent = _fallback_intent(state["user_input"])
        complaint_id = None

    has_complaint_context = bool(state.get("complaint_id")) or bool(state.get("current_complaint"))
    if has_complaint_context and _looks_like_correction(state["user_input"]):
        return {
            "intent": "update_complaint",
            "complaint_id": state.get("complaint_id"),
        }
    if intent == "general_chat" and _looks_like_new_complaint(state["user_input"]):
        intent = "create_complaint"
    
    return {
        "intent": intent,
        "complaint_id": complaint_id or state.get("complaint_id"),
    }


# ==================== NODE 2: DATA EXTRACTION ====================
async def extract_complaint_data(state: AgentState) -> dict:
    """
    Node 2: Extracts structured complaint fields from text.
    Handles both natural language and document text.
    Uses structured output to force valid JSON.
    """
    llm = get_llm(temperature=0.1)
    structured_llm = llm.with_structured_output(ComplaintExtraction)
    
    # Use document text if available, otherwise use the user's message
    text_to_extract = state.get("document_text") or state["user_input"]
    has_update_context = bool(state.get("complaint_id")) or bool(state.get("current_complaint"))
    looks_like_update = _looks_like_correction(state["user_input"])
    explicit_correction = _extract_explicit_correction(text_to_extract) if looks_like_update else {}

    if has_update_context and looks_like_update and explicit_correction:
        merged = _merge_extraction_with_current(state, explicit_correction, text_to_extract)
        return {"extracted_complaint": merged}
    
    messages = [
        SystemMessage(content=EXTRACTION_SYSTEM_PROMPT),
        HumanMessage(content=text_to_extract),
    ]
    
    try:
        extracted: ComplaintExtraction = await structured_llm.ainvoke(messages)
        extracted_data = _structured_result_to_dict(extracted)
        if not any(value is not None for value in extracted_data.values()):
            extracted_data.update(_fallback_extraction(text_to_extract))
        if has_update_context and looks_like_update:
            extracted_data = _merge_extraction_with_current(state, extracted_data, text_to_extract)
        return {"extracted_complaint": extracted_data}
    except Exception as e:
        fallback = _fallback_extraction(text_to_extract)
        if has_update_context and looks_like_update:
            fallback = _merge_extraction_with_current(state, fallback, text_to_extract)
        if any(value is not None for value in fallback.values()):
            return {"extracted_complaint": fallback}
        return {
            "extracted_complaint": None,
            "final_response": f"I had trouble extracting the complaint details. Could you provide the information more clearly? Error: {str(e)}",
            "action": "none",
        }


# ==================== NODE 3: RISK ASSESSMENT ====================
async def assess_risk(state: AgentState) -> dict:
    """
    Node 3: AI Co-pilot risk assessment.
    Given extracted complaint data, generates severity, actions, and confidence.
    """
    # Skip if extraction failed
    if state.get("extracted_complaint") is None:
        return {"risk_assessment": None}
    
    llm = get_llm(temperature=0.2)
    structured_llm = llm.with_structured_output(RiskAssessment)
    
    # Build a summary of the complaint for the risk assessor
    complaint_summary = "\n".join([
        f"{k.replace('_', ' ').title()}: {v}"
        for k, v in state["extracted_complaint"].items()
        if v is not None
    ])
    
    messages = [
        SystemMessage(content=RISK_ASSESSMENT_SYSTEM_PROMPT),
        HumanMessage(content=complaint_summary),
    ]
    
    try:
        risk: RiskAssessment = await structured_llm.ainvoke(messages)
        return {"risk_assessment": _structured_result_to_dict(risk)}
    except Exception as e:
        # Fallback risk assessment
        return {
            "risk_assessment": {
                "severity_classification": "Major",
                "suggested_action": "Route to QA investigation pending detailed assessment",
                "risk_summary": f"Automated assessment encountered an error. Defaulting to Major pending manual review. Error: {str(e)}",
                "confidence_score": 0.5,
            }
        }


# ==================== NODE 4: DATABASE PERSISTENCE ====================
async def persist_complaint(state: AgentState) -> dict:
    """
    Node 4: Saves or updates the complaint in the database.
    This is where the agent interacts with our service layer.
    """
    db = state["db"]
    intent = state["intent"]
    extracted = _coerce_dict(state.get("extracted_complaint"))
    risk = _coerce_dict(state.get("risk_assessment"))
    
    # If extraction failed, skip persistence
    if not extracted:
        return {"db_result": None, "action": "none"}
    
    # Convert date strings to Python date objects
    def parse_date(date_str: Optional[str]):
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            return None
    
    # Merge extracted data with risk assessment
    complaint_data = {
        **extracted,
        **_build_ai_fields(risk),
        "source_text": state.get("document_text") or state["user_input"],
    }
    
    # Parse dates
    for field in ["manufacturing_date", "expiry_date", "complaint_date"]:
        if field in complaint_data and isinstance(complaint_data[field], str):
            complaint_data[field] = parse_date(complaint_data[field])
    
    try:
        if intent == "update_complaint" and state.get("complaint_id"):
            # Preserve current values and only overwrite explicitly corrected fields.
            update_data = _merge_update_payload(state, extracted)
            update_data = {k: v for k, v in update_data.items() if v is not None}
            update_schema = ComplaintUpdate(**update_data)
            result = await complaint_service.update_complaint(
                db, state["complaint_id"], update_schema
            )
            action = "update"
            if not result:
                return {
                    "db_result": None,
                    "final_response": f"I couldn't find complaint #{state['complaint_id']} to update. Please check the ID.",
                    "action": "none",
                }
        else:
            # Create new complaint
            create_schema = ComplaintCreate(**complaint_data)
            result = await complaint_service.create_complaint(db, create_schema)
            action = "create"
        
        return {"db_result": result, "action": action}
    
    except Exception as e:
        return {
            "db_result": None,
            "final_response": f"I extracted the information but couldn't save it to the database. Error: {str(e)}",
            "action": "none",
        }


# ==================== NODE 5: RESPONSE GENERATION ====================
async def generate_response(state: AgentState) -> dict:
    """
    Node 5: Generates a natural language response for the user.
    Also handles general_chat intent.
    """
    intent = state["intent"]
    extracted = state.get("extracted_complaint")
    risk = state.get("risk_assessment")
    db_result = state.get("db_result")
    
    # If a final_response was already set (error case), preserve it
    if state.get("final_response") and not db_result:
        return {
            "final_response": state["final_response"],
            "action": state.get("action", "none"),
        }
    
    if intent == "general_chat":
        llm = get_llm_for_chat(temperature=0.7)
        messages = [
            SystemMessage(content="You are a helpful pharmaceutical complaint intake assistant."),
            HumanMessage(content=state["user_input"]),
        ]
        response = await llm.ainvoke(messages)
        return {
            "final_response": response.content,
            "action": "none",
        }
    
    # Build a professional summary for create/update/extract
    if db_result:
        product = db_result.product_name or "the product"
        batch = db_result.batch_lot_number or "N/A"
        severity = db_result.ai_severity_classification or "Pending"
        action_taken = db_result.ai_suggested_action or "Pending review"
        
        if intent == "update_complaint":
            response_text = f"I've updated complaint #{db_result.id} with the corrected information."
        else:
            response_text = (
                f"✅ I've logged the complaint successfully.\n\n"
                f"**Complaint ID:** #{db_result.id}\n"
                f"**Product:** {product}\n"
                f"**Batch:** {batch}\n"
                f"**AI Severity:** {severity}\n"
                f"**Suggested Action:** {action_taken}\n\n"
                f"The form on the left has been populated. Please review and click 'Save Complaint' to finalize."
            )
        
        return {"final_response": response_text, "action": state.get("action", "none")}
    
    # Fallback
    return {
        "final_response": "I've processed your request. Please review the extracted information.",
        "action": "none",
    }


# ==================== CONDITIONAL EDGE LOGIC ====================
def route_after_intent(state: AgentState) -> str:
    """
    Determines which node to run after intent classification.
    This is the 'brain' of the routing logic.
    """
    intent = state.get("intent", "general_chat")
    
    if intent in ("create_complaint", "extract_document"):
        return "extract"
    elif intent == "update_complaint":
        return "extract"
    else:
        return "respond"


# ==================== BUILD THE GRAPH ====================
def build_complaint_agent():
    """
    Constructs the LangGraph state machine.
    Returns a compiled graph ready to be invoked.
    """
    # Initialize the state graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("classify", classify_intent)
    workflow.add_node("extract", extract_complaint_data)
    workflow.add_node("assess_risk", assess_risk)
    workflow.add_node("persist", persist_complaint)
    workflow.add_node("respond", generate_response)
    
    # Add edges
    workflow.set_entry_point("classify")
    
    # Conditional routing after classification
    workflow.add_conditional_edges(
        "classify",
        route_after_intent,
        {
            "extract": "extract",
            "respond": "respond",
        },
    )
    
    # Linear flow for extraction → risk → persist → respond
    workflow.add_edge("extract", "assess_risk")
    workflow.add_edge("assess_risk", "persist")
    workflow.add_edge("persist", "respond")
    
    # End the graph at respond
    workflow.add_edge("respond", END)
    
    # Compile the graph
    return workflow.compile()


# Singleton instance (graphs are stateless and reusable)
complaint_agent = build_complaint_agent()
