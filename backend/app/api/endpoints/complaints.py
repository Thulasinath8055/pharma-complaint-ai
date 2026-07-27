"""
FastAPI router for complaint endpoints.
These are the HTTP routes the frontend (and AI agent) will call.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_db
from app.schemas.complaint import ComplaintCreate, ComplaintUpdate, ComplaintResponse
from app.services import complaint_service

# Create a router instance.
# prefix="/complaints" means all routes in this file start with /complaints
# tags=["Complaints"] groups them in the Swagger UI
router = APIRouter(prefix="/complaints", tags=["Complaints"])


@router.post(
    "/",
    response_model=ComplaintResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new complaint",
)
async def create_complaint_endpoint(
    complaint: ComplaintCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    POST /complaints
    
    Creates a new complaint. Used by:
    - The AI agent after extracting data from text or PDF
    - Manual form submission (if needed)
    
    The AI co-pilot will call this automatically after parsing user input.
    """
    return await complaint_service.create_complaint(db, complaint)


@router.get(
    "/{complaint_id}",
    response_model=ComplaintResponse,
    summary="Get a complaint by ID",
)
async def get_complaint_endpoint(
    complaint_id: int,
    db: AsyncSession = Depends(get_db),
):
    """
    GET /complaints/{id}
    
    Retrieves a single complaint. Returns 404 if not found.
    The frontend calls this to display complaint details.
    """
    db_complaint = await complaint_service.get_complaint(db, complaint_id)
    if not db_complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint with id {complaint_id} not found",
        )
    return db_complaint


@router.get(
    "/",
    response_model=List[ComplaintResponse],
    summary="List complaints",
)
async def list_complaints_endpoint(
    skip: int = Query(default=0, ge=0, description="Number of records to skip"),
    limit: int = Query(default=20, ge=1, le=100, description="Max records to return"),
    status: Optional[str] = Query(default=None, description="Filter by status"),
    db: AsyncSession = Depends(get_db),
):
    """
    GET /complaints?skip=0&limit=20&status=Pending%20Triage
    
    Lists complaints with pagination and optional status filter.
    Default page size is 20 (production-safe).
    """
    return await complaint_service.get_complaints(db, skip=skip, limit=limit, status=status)


@router.patch(
    "/{complaint_id}",
    response_model=ComplaintResponse,
    summary="Update a complaint",
)
async def update_complaint_endpoint(
    complaint_id: int,
    update_data: ComplaintUpdate,
    db: AsyncSession = Depends(get_db),
):
    """
    PATCH /complaints/{id}
    
    Partially updates a complaint. This is the KEY endpoint for the AI edit tool.
    When the user says "sorry, the batch number is BMX24602", the AI calls this
    with only the batch_lot_number field set.
    
    WHY PATCH not PUT?
    - PUT requires sending the ENTIRE resource.
    - PATCH allows sending ONLY the changed fields.
    - The AI only knows what changed, so PATCH is correct.
    """
    updated = await complaint_service.update_complaint(db, complaint_id, update_data)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint with id {complaint_id} not found",
        )
    return updated


@router.delete(
    "/{complaint_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a complaint",
)
async def delete_complaint_endpoint(
    complaint_id: int,
    db: AsyncSession = Depends(get_db),
):
    """
    DELETE /complaints/{id}
    
    Removes a complaint permanently.
    """
    deleted = await complaint_service.delete_complaint(db, complaint_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint with id {complaint_id} not found",
        )
    return None  # 204 No Content