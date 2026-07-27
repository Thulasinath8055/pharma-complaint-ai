"""
Backwards-compatible shim for the older singular module name.

The project now keeps the actual schema definitions in `complaints.py`,
but some imports still reference `app.schemas.complaint`.
"""

from app.schemas.complaints import (
    ComplaintBase,
    ComplaintCreate,
    ComplaintUpdate,
    ComplaintResponse,
    ChatRequest,
    ChatResponse,
    ChatMessage,
)

