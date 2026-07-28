"""
Complaint Service Layer.
ALL business logic for complaints lives here.
The API routers are thin wrappers around these functions.
"""

from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.models.complaint import Complaint
from app.schemas.complaint import ComplaintCreate, ComplaintUpdate


async def create_complaint(db: AsyncSession, complaint_data: ComplaintCreate) -> Complaint:
    """
    Creates a new complaint in the database.
    
    WHY separate create from the endpoint?
    - We might create complaints from the AI agent, a CLI script, or a bulk import.
    - Centralizing the logic here prevents code duplication.
    """
    # Convert Pydantic model to dict, excluding unset fields
    data = complaint_data.model_dump(exclude_unset=True)
    
    # Create the ORM instance
    db_complaint = Complaint(**data)
    
    # Add to session (not committed yet)
    db.add(db_complaint)
    
    # Flush sends the INSERT to the DB and assigns the auto-increment ID
    # We flush here so the returned object has its ID populated
    await db.flush()
    
    # Commit the transaction
    await db.commit()
    
    # Refresh reloads the object from the DB (populates server_default fields like created_at)
    await db.refresh(db_complaint)
    
    return db_complaint


async def get_complaint(db: AsyncSession, complaint_id: int) -> Optional[Complaint]:
    """
    Retrieves a single complaint by ID.
    Returns None if not found (let the router decide to 404).
    """
    result = await db.execute(
        select(Complaint).where(Complaint.id == complaint_id)
    )
    return result.scalar_one_or_none()


async def get_complaints(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None
) -> List[Complaint]:
    """
    Retrieves a paginated list of complaints.
    Optional filtering by status.
    
    WHY pagination? In production, a table could have millions of rows.
    Returning everything at once would crash the server and the frontend.
    """
    query = select(Complaint).order_by(desc(Complaint.created_at))
    
    if status:
        query = query.where(Complaint.status == status)
    
    # offset = skip, limit = page size
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    return result.scalars().all()


async def update_complaint(
    db: AsyncSession,
    complaint_id: int,
    update_data: ComplaintUpdate
) -> Optional[Complaint]:
    """
    Partially updates a complaint.
    Only updates fields that are explicitly provided (not None).
    
    This is the core of the 'Edit Complaint' feature.
    The AI agent calls this when the user says 'sorry, the batch number is...'
    """
    # Fetch the existing complaint
    db_complaint = await get_complaint(db, complaint_id)
    if not db_complaint:
        return None
    
    # Convert to dict, excluding fields that weren't explicitly set
    update_dict = update_data.model_dump(exclude_unset=True)

    # Normalize blank strings from form payloads into None so nullable
    # columns and enums do not receive invalid empty-string values.
    for field, value in list(update_dict.items()):
        if isinstance(value, str) and value.strip() == "":
            update_dict[field] = None

    # Pydantic already validates enum-like values on the API boundary, but
    # this extra guard keeps patch updates resilient when the frontend sends
    # raw form state.
    for enum_field in ("initial_severity", "priority", "status"):
        if enum_field in update_dict and update_dict[enum_field] is not None:
            update_dict[enum_field] = str(update_dict[enum_field])
    
    # Dynamically update only the provided fields
    for field, value in update_dict.items():
        setattr(db_complaint, field, value)
    
    # Mark as modified and commit
    db.add(db_complaint)
    await db.commit()
    await db.refresh(db_complaint)
    
    return db_complaint


async def delete_complaint(db: AsyncSession, complaint_id: int) -> bool:
    """
    Soft-delete is preferred in production (set a 'deleted_at' flag).
    For this project, we do a hard delete for simplicity.
    Returns True if deleted, False if not found.
    """
    db_complaint = await get_complaint(db, complaint_id)
    if not db_complaint:
        return False
    
    await db.delete(db_complaint)
    await db.commit()
    return True
