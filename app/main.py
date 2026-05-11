"""
Main FastAPI application entry point.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.api.routes import health, predictions

# Get settings
settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title="DermaVision API",
    description="AI-powered skin cancer detection API using deep learning for analyzing dermatological images",
    version=settings.api_version
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Include routers
app.include_router(
    health.router,
    prefix="/api/v1",
    tags=["health"]
)

app.include_router(
    predictions.router,
    prefix="/api/v1",
    tags=["predictions"]
)
