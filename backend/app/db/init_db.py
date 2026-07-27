"""
Database initialization script.
Creates all tables defined in our models.
Run this once when setting up a fresh database.
"""

import asyncio
from app.db.base import engine, Base
from app.models.complaint import Complaint  # noqa: F401 — registers the model


async def init_database() -> None:
    """
    Drops and recreates all tables.
    WARNING: In production, use Alembic migrations instead of drop_all/create_all!
    For this one-day project, this is acceptable for rapid iteration.
    """
    async with engine.begin() as conn:
        # Uncomment the next line if you want to reset everything
        # await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Database tables created successfully.")


if __name__ == "__main__":
    asyncio.run(init_database())