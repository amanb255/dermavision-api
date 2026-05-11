"""
Pydantic schemas for request and response models.
"""
from datetime import datetime
from typing import Dict, Optional, List
from pydantic import BaseModel, Field, field_validator


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""

    status: str = Field(..., description="API status")
    timestamp: datetime = Field(default_factory=datetime.now, description="Current timestamp")
    api_version: str = Field(..., description="API version")
    model: Dict[str, str] = Field(..., description="Model information")


class PredictionData(BaseModel):
    """Detailed prediction data for a skin lesion analysis."""

    id: str = Field(..., min_length=1, description="Unique prediction identifier")
    class_index: int = Field(..., ge=0, le=6, description="Predicted class index (0-6)")
    class_name: str = Field(..., min_length=1, description="Technical class name")
    display_name: str = Field(..., min_length=1, description="User-friendly display name")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Prediction confidence (0-1)")
    all_probabilities: List[float] = Field(
        ...,
        min_length=7,
        max_length=7,
        description="Probability distribution for all 7 classes"
    )
    description: str = Field(..., min_length=1, description="Medical description of the condition")
    severity: str = Field(..., min_length=1, description="Severity level (low/medium/high)")
    timestamp: datetime = Field(default_factory=datetime.now, description="Prediction timestamp")

    @field_validator('all_probabilities')
    @classmethod
    def validate_probabilities(cls, v: List[float]) -> List[float]:
        """Validate that all probabilities are between 0 and 1."""
        if not all(0.0 <= prob <= 1.0 for prob in v):
            raise ValueError("All probabilities must be between 0 and 1")
        return v


class PredictionResponse(BaseModel):
    """Response model for prediction endpoint."""

    success: bool = Field(..., description="Whether the prediction was successful")
    data: Optional[PredictionData] = Field(None, description="Prediction data if successful")
    error: Optional[str] = Field(None, description="Error message if prediction failed")


class PatientInfo(BaseModel):
    """Patient information for report generation."""

    id: str = Field(..., min_length=1, description="Patient identifier")
    scan_date: str = Field(..., min_length=1, description="Date of the scan")


class ReportRequest(BaseModel):
    """Request model for report generation."""

    report_id: str = Field(..., min_length=1, description="Unique report identifier")
    prediction: Dict = Field(..., description="Prediction data dictionary")
    image_data: str = Field(..., min_length=1, description="Base64 encoded image data")
    notes: Optional[str] = Field(None, description="Optional additional notes")
    timestamp: datetime = Field(default_factory=datetime.now, description="Report generation timestamp")
    patient_info: PatientInfo = Field(..., description="Patient information")


class ErrorResponse(BaseModel):
    """Response model for error cases."""

    success: bool = Field(default=False, description="Always False for error responses")
    error: Dict[str, str] = Field(..., description="Error details dictionary")
