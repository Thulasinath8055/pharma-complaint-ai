"""
Import all models here so they're registered with SQLAlchemy's metadata.
This ensures Base.metadata knows about every table.
"""

from app.models.complaint import Complaint