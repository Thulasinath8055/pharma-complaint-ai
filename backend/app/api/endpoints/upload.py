"""
File upload endpoint for complaint documents.
Extracts text from PDF, TXT, DOCX, EML and returns it to the frontend.
The frontend then sends this text to the AI chat for processing.
"""

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.utils.document_parser import extract_text_from_document

router = APIRouter(prefix="/upload", tags=["Document Upload"])


@router.post(
    "/",
    summary="Upload and extract text from complaint document",
)
async def upload_document(file: UploadFile = File(...)):
    """
    POST /upload/
    
    Accepts PDF, TXT, DOCX, or EML files.
    Returns the extracted plain text, which the frontend feeds into the AI chat.
    
    WHY separate upload from chat?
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
    
    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "extracted_text": extracted_text,
        "text_length": len(extracted_text),
    }