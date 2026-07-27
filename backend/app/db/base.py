"""
Database engine and session factory.
This is the heart of our database connectivity.
"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

from app.core.config import settings


# Create the async database engine.
# pool_pre_ping=True: verifies connections are alive before using them.
# Prevents "server closed the connection unexpectedly" errors in production.
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,  # Logs SQL queries in debug mode
    pool_pre_ping=True,
    future=True,
)

# Session factory: creates new AsyncSession instances.
# expire_on_commit=False: keeps objects usable after session.commit().
# This is critical for FastAPI because we often return ORM objects after committing.
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

# Base class for all ORM models.
# Every model class will inherit from this.
Base = declarative_base()


async def get_db() -> AsyncSession:
    """
    Dependency generator for FastAPI.
    Yields a database session and guarantees cleanup.
    Usage: async def my_endpoint(db: AsyncSession = Depends(get_db))
    
    WHY async generator? FastAPI's Depends() calls this, gets the session,
    injects it into the endpoint, and automatically closes it when the request ends.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()