"""
Health check endpoint for API status monitoring.
"""
from datetime import datetime
from fastapi import APIRouter
from app.models.schemas import HealthResponse
from app.core.config import get_settings

router = APIRouter()
settings = get_settings()


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Health check endpoint that returns API status and model information.

    Returns:
        HealthResponse: API status, timestamp, version, and model info
    """
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(),
        api_version=settings.api_version,
        model={
            "name": "DermaVision CNN",
            "version": "1.0"
        }
    )
