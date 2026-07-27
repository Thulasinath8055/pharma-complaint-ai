"""
Document parsing utilities.
Extracts plain text from PDF, DOCX, TXT, and EML files.
"""

import io
from typing import Optional
from fastapi import UploadFile, HTTPException

try:
    from pypdf import PdfReader
except ImportError:
    from PyPDF2 import PdfReader  # Fallback


async def extract_text_from_document(file: UploadFile) -> str:
    """
    Extracts text from uploaded documents.
    Supports PDF, TXT, and attempts DOCX/EML.
    
    WHY async? FastAPI file uploads are async. We don't want to block
    the event loop while reading a 10MB PDF.
    """
    filename = file.filename or ""
    content_type = file.content_type or ""
    
    # Read file into memory (UploadFile is a SpooledTemporaryFile)
    content = await file.read()
    
    if filename.lower().endswith(".pdf") or "pdf" in content_type:
        return _extract_pdf(content)
    
    elif filename.lower().endswith(".txt") or "text/plain" in content_type:
        return content.decode("utf-8", errors="replace")
    
    elif filename.lower().endswith(".docx") or "word" in content_type:
        # For a one-day project, we return a message. 
        # In production, add python-docx dependency.
        raise HTTPException(
            status_code=400,
            detail="DOCX parsing requires 'python-docx'. For this demo, please upload PDF or TXT."
        )
    
    elif filename.lower().endswith(".eml") or "message" in content_type:
        return _extract_eml(content)
    
    else:
        # Try to decode as text as a last resort
        try:
            return content.decode("utf-8", errors="replace")
        except Exception:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {content_type}. Supported: PDF, TXT, DOCX, EML."
            )


def _extract_pdf(content: bytes) -> str:
    """
    Extracts text from PDF bytes using PyPDF.
    Handles multi-page documents.
    """
    reader = PdfReader(io.BytesIO(content))
    text_parts = []
    
    for page_num, page in enumerate(reader.pages, 1):
        try:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(f"--- Page {page_num} ---\n{page_text}")
        except Exception as e:
            text_parts.append(f"--- Page {page_num} [EXTRACTION ERROR: {e}] ---")
    
    full_text = "\n\n".join(text_parts)
    
    if not full_text.strip():
        raise HTTPException(
            status_code=422,
            detail="PDF appears to be scanned/image-based with no extractable text."
        )
    
    return full_text


def _extract_eml(content: bytes) -> str:
    """
    Basic EML (email) text extraction.
    In production, use the 'email' module from the standard library.
    """
    try:
        import email
        from email import policy
        
        msg = email.message_from_bytes(content, policy=policy.default)
        body = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body += part.get_content()
        else:
            body = msg.get_content()
        
        # Include headers for context
        headers = f"From: {msg.get('From', '')}\nTo: {msg.get('To', '')}\nSubject: {msg.get('Subject', '')}\nDate: {msg.get('Date', '')}\n\n"
        return headers + body
    except Exception as e:
        # Fallback: return raw text
        return content.decode("utf-8", errors="replace")