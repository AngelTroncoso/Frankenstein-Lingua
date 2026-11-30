"""
Health check endpoints
"""
from datetime import datetime
from fastapi import APIRouter, status
from typing import Dict, Any

router = APIRouter()


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check() -> Dict[str, Any]:
    """
    Basic health check endpoint
    Returns current system status and timestamp
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/ready", status_code=status.HTTP_200_OK)
async def readiness_check() -> Dict[str, Any]:
    """
    Readiness check - verifies all dependencies are available
    Checks ChromaDB connection and model availability
    """
    checks = {
        "chromadb": True,  # TODO: Add actual ChromaDB connection check when RAG implemented
        "models": True      # TODO: Add model availability check
    }
    
    ready = all(checks.values())
    
    return {
        "ready": ready,
        "checks": checks
    }
