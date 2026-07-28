"""
AI Chat endpoint.
This is the frontend's main interface to the LangGraph agent.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_db
from app.schemas.complaint import ChatRequest, ChatResponse, ComplaintResponse
from app.agents.complaint_agent import complaint_agent
from app.services import complaint_service

router = APIRouter(prefix="/chat", tags=["AI Chat"])


@router.post(
    "/",
    response_model=ChatResponse,
    summary="Chat with the AI Complaint Intake Assistant",
)
async def chat_with_ai(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    POST /chat/
    
    The main AI co-pilot endpoint.
    Receives user messages (or pasted document text) and routes through
    the LangGraph agent for intent classification, extraction, risk assessment,
    and database persistence.
    
    WHY pass the entire current_complaint in the request?
    - It gives the agent context about what the form currently contains.
    - In a future enhancement, the agent could compare old vs new values.
    - For now, we use it to set the complaint_id for updates.
    """
    # Determine complaint_id from request
    complaint_id = request.complaint_id
    
    # If user referenced an existing complaint, verify it exists
    if complaint_id:
        existing = await complaint_service.get_complaint(db, complaint_id)
        if not existing:
            raise HTTPException(
                status_code=404,
                detail=f"Complaint #{complaint_id} not found"
            )
    
    # Build the initial state for LangGraph
    # The agent will flow: classify → extract → assess → persist → respond
    initial_state = {
        "messages": [],
        "db": db,
        "user_input": request.message,
        "document_text": None,  # Set if frontend sends extracted doc text
        "complaint_id": complaint_id,
        "current_complaint": request.current_complaint.model_dump() if request.current_complaint else None,
        "intent": None,
        "extracted_complaint": None,
        "risk_assessment": None,
        "db_result": None,
        "final_response": "",
        "action": "none",
    }
    
    try:
        # Execute the LangGraph agent asynchronously
        result = await complaint_agent.ainvoke(initial_state)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI agent error: {str(e)}"
        )
    
    # Convert the ORM result to Pydantic response if present
    saved_complaint = None
    if result.get("db_result"):
        saved_complaint = ComplaintResponse.model_validate(result["db_result"])
    
    return ChatResponse(
        reply=result["final_response"],
        action=result.get("action", "none"),
        extracted_complaint=result.get("extracted_complaint"),
        saved_complaint=saved_complaint,
        updated_complaint=saved_complaint if result.get("action") == "update" else None,
        complaint_id=saved_complaint.id if saved_complaint else result.get("complaint_id"),
    )
