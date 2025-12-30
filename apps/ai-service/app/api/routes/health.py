"""
Health Check Routes
"""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check():
    """Basic health check endpoint."""
    return {"status": "healthy"}


@router.get("/health/ready")
async def readiness_check():
    """
    Readiness check - verifies all dependencies are available.
    
    In production, this would check:
    - Database connection
    - Pinecone connection
    - OpenAI API availability
    """
    # TODO: Add actual dependency checks
    return {
        "status": "ready",
        "checks": {
            "database": "ok",
            "pinecone": "ok",
            "openai": "ok"
        }
    }
