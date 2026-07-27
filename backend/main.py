"""
Main FastAPI application entry point.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.base import engine, Base

# Import the complaint router
from app.api.endpoints import complaints


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handles startup and shutdown logic."""
    print(f"🚀 Starting {settings.app_name}")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Database tables verified.")
    
    yield
    
    print("🛑 Shutting down...")
    await engine.dispose()
    print("✅ Database engine disposed.")


app = FastAPI(
    title=settings.app_name,
    description="AI-powered pharmaceutical complaint intake system",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# === REGISTER ROUTERS ===
# Include the complaints router
# The prefix is already set in the router itself
app.include_router(complaints.router)

# Health check
@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "app": settings.app_name}


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": f"Welcome to {settings.app_name}",
        "docs": "/docs",
        "health": "/health",
    }