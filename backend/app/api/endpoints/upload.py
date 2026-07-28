"""
File upload endpoint for complaint documents.
Extracts text from PDF, TXT, DOCX, EML and runs the complaint pipeline.
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_db
from app.utils.document_parser import extract_text_from_document
from app.agents.complaint_agent import complaint_agent
from app.schemas.complaint import ChatResponse, ComplaintResponse

router = APIRouter(prefix="/upload", tags=["Document Upload"])


@router.post(
    "/",
    summary="Upload and extract text from complaint document",
    response_model=ChatResponse,
)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """
    POST /upload/
    
    Accepts PDF, TXT, DOCX, or EML files.
    Extracts the text, runs complaint extraction/risk assessment/persistence,
    and returns the created complaint payload.
    
    WHY keep upload separate from chat?
    - Upload is I/O bound (reading files).
    - Chat is CPU/LLM bound (inference).
    - Separating them lets the frontend show extraction progress independently.
    """
    # Validate file size (10MB max per assignment)
    MAX_SIZE = 10 * 1024 * 1024  # 10MB in bytes
    
    content = await file.read()
    if len(content) > MAX_SIZE:
        raise HTTPException(status_code=413, detail="File exceeds 10MB limit")
    
    # Reset file pointer so our parser can read it again
    await file.seek(0)
    
    # Extract text
    try:
        extracted_text = await extract_text_from_document(file)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to extract text from document: {str(e)}"
        )
    
    initial_state = {
        "messages": [],
        "db": db,
        "user_input": extracted_text,
        "document_text": extracted_text,
        "complaint_id": None,
        "current_complaint": None,
        "intent": None,
        "extracted_complaint": None,
        "risk_assessment": None,
        "db_result": None,
        "final_response": "",
        "action": "none",
    }

    try:
        result = await complaint_agent.ainvoke(initial_state)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI agent error while processing uploaded document: {str(e)}",
        )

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
