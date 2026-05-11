"""
Prediction endpoint for skin cancer detection.
"""
import uuid
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import Response
from app.models.schemas import PredictionResponse, PredictionData, ReportRequest
from app.services.model_service import ModelService
from app.services.pdf_service import PDFService
from app.utils.image_processing import validate_image, preprocess_image, ImageValidationError

router = APIRouter()


@router.post("/predict", response_model=PredictionResponse, status_code=200)
async def predict(file: UploadFile = File(...)) -> PredictionResponse:
    """
    Predict skin cancer type from an uploaded image.

    Args:
        file: Uploaded image file (JPEG or PNG, max 5MB)

    Returns:
        PredictionResponse: Prediction result with class, confidence, and details

    Raises:
        HTTPException: 400 if validation fails, 500 if prediction fails
    """
    try:
        # Read file bytes
        image_bytes = await file.read()

        # Validate the image
        validate_image(image_bytes, file.content_type)

        # Preprocess the image
        preprocessed_image = preprocess_image(image_bytes)

        # Get model service instance
        model_service = ModelService()

        # Run prediction
        prediction_result = model_service.predict(preprocessed_image)

        # Extract prediction data
        class_index = prediction_result["class_index"]
        confidence = prediction_result["confidence"]
        all_probabilities = prediction_result["all_probabilities"]
        class_info = prediction_result["class_info"]

        # Create prediction data
        prediction_data = PredictionData(
            id=str(uuid.uuid4()),
            class_index=class_index,
            class_name=class_info["name"],
            display_name=class_info["display_name"],
            confidence=confidence,
            all_probabilities=all_probabilities,
            description=class_info["description"],
            severity=class_info["severity"],
            timestamp=datetime.now()
        )

        return PredictionResponse(
            success=True,
            data=prediction_data,
            error=None
        )

    except ImageValidationError as e:
        # Image validation errors - return 400 with error response
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "data": None,
                "error": str(e)
            }
        )

    except Exception as e:
        # Unexpected errors
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "data": None,
                "error": f"Prediction failed: {str(e)}"
            }
        )


@router.post("/generate-report", status_code=200)
async def generate_report(request: ReportRequest) -> Response:
    """
    Generate a PDF report from prediction data.

    Args:
        request: ReportRequest containing prediction data and report metadata

    Returns:
        Response: PDF document with application/pdf content-type

    Raises:
        HTTPException: 500 if report generation fails
    """
    try:
        # Prepare report data for PDF service
        report_data = {
            "report_id": request.report_id,
            "timestamp": request.timestamp.isoformat(),
            "patient_name": request.patient_info.id,  # Using ID as name since patient schema only has id
            "patient_age": "N/A",  # Not available in current schema
            "image": request.image_data,
            "prediction": request.prediction,
            "notes": request.notes
        }

        # Generate PDF using PDFService
        pdf_service = PDFService()
        pdf_bytes = pdf_service.generate_report(report_data)

        # Return PDF as response with appropriate headers
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=report_{request.report_id}.pdf"
            }
        )

    except Exception as e:
        # Report generation errors
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "error": f"Report generation failed: {str(e)}"
            }
        )
