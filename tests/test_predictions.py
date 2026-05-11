"""
Tests for the prediction endpoint.
Following TDD principles - tests written first.
"""
import io
import pytest
from PIL import Image
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def create_test_image_file(width: int = 100, height: int = 100, format: str = "PNG", color: str = "red"):
    """
    Helper function to create a test image file.

    Args:
        width: Image width in pixels
        height: Image height in pixels
        format: Image format (PNG, JPEG)
        color: Image color

    Returns:
        BytesIO object containing the image data
    """
    img = Image.new("RGB", (width, height), color=color)
    img_bytes = io.BytesIO()
    img.save(img_bytes, format=format)
    img_bytes.seek(0)  # Reset pointer to beginning
    return img_bytes


def test_predict_endpoint_accepts_valid_image():
    """Test that the predict endpoint accepts and processes a valid image."""
    # Create a valid test image
    test_image = create_test_image_file()

    # Send POST request with the image
    response = client.post(
        "/api/v1/predict",
        files={"file": ("test_image.png", test_image, "image/png")}
    )

    # Should return 200 OK
    assert response.status_code == 200


def test_predict_endpoint_returns_prediction():
    """Test that the predict endpoint returns a valid prediction response."""
    # Create a valid test image
    test_image = create_test_image_file()

    # Send POST request
    response = client.post(
        "/api/v1/predict",
        files={"file": ("test_image.png", test_image, "image/png")}
    )

    # Check response structure
    data = response.json()
    assert "success" in data
    assert data["success"] is True

    # Check prediction data structure
    assert "data" in data
    prediction_data = data["data"]
    assert prediction_data is not None

    # Check all required fields in PredictionData
    assert "id" in prediction_data
    assert "class_index" in prediction_data
    assert "class_name" in prediction_data
    assert "display_name" in prediction_data
    assert "confidence" in prediction_data
    assert "all_probabilities" in prediction_data
    assert "description" in prediction_data
    assert "severity" in prediction_data
    assert "timestamp" in prediction_data

    # Validate data types and ranges
    assert isinstance(prediction_data["id"], str)
    assert isinstance(prediction_data["class_index"], int)
    assert 0 <= prediction_data["class_index"] <= 6
    assert isinstance(prediction_data["class_name"], str)
    assert isinstance(prediction_data["display_name"], str)
    assert isinstance(prediction_data["confidence"], float)
    assert 0.0 <= prediction_data["confidence"] <= 1.0
    assert isinstance(prediction_data["all_probabilities"], list)
    assert len(prediction_data["all_probabilities"]) == 7
    assert all(0.0 <= p <= 1.0 for p in prediction_data["all_probabilities"])
    assert isinstance(prediction_data["description"], str)
    assert isinstance(prediction_data["severity"], str)
    assert isinstance(prediction_data["timestamp"], str)


def test_predict_endpoint_rejects_no_file():
    """Test that the predict endpoint rejects requests without a file."""
    # Send POST request without a file
    response = client.post("/api/v1/predict")

    # Should return 422 Unprocessable Entity
    assert response.status_code == 422


def test_predict_endpoint_rejects_invalid_format():
    """Test that the predict endpoint rejects invalid file formats."""
    # Create a text file pretending to be an image
    invalid_file = io.BytesIO(b"This is not an image")

    # Send POST request with invalid format
    response = client.post(
        "/api/v1/predict",
        files={"file": ("test.txt", invalid_file, "text/plain")}
    )

    # Should return 400 Bad Request
    assert response.status_code == 400

    # Check error response (FastAPI HTTPException returns detail)
    data = response.json()
    assert "detail" in data
    # The detail contains our error structure
    detail = data["detail"]
    assert "success" in detail
    assert detail["success"] is False
    assert "error" in detail


def test_predict_endpoint_rejects_oversized_file():
    """Test that the predict endpoint rejects files exceeding size limit."""
    # Create an oversized file (> 5MB)
    # Note: We'll create a very large image that will exceed the limit when encoded
    oversized_data = io.BytesIO(b"x" * (6 * 1024 * 1024))  # 6MB of data

    # Send POST request with oversized file
    response = client.post(
        "/api/v1/predict",
        files={"file": ("large.png", oversized_data, "image/png")}
    )

    # Should return 400 Bad Request
    assert response.status_code == 400

    # Check error response (FastAPI HTTPException returns detail)
    data = response.json()
    assert "detail" in data
    # The detail contains our error structure
    detail = data["detail"]
    assert "success" in detail
    assert detail["success"] is False
    assert "error" in detail


def test_generate_report_endpoint_returns_pdf():
    """Test that the generate-report endpoint returns a valid PDF."""
    from datetime import datetime

    # Create a valid report request body
    report_request = {
        "report_id": "test-report-123",
        "prediction": {
            "id": "pred-123",
            "class_index": 2,
            "class_name": "melanoma",
            "display_name": "Melanoma",
            "confidence": 0.85,
            "all_probabilities": [0.05, 0.10, 0.85, 0.00, 0.00, 0.00, 0.00],
            "description": "Melanoma is a type of skin cancer.",
            "severity": "high",
            "class_names": ["akiec", "bcc", "melanoma", "bkl", "df", "nv", "vasc"]
        },
        "image_data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
        "notes": "Test clinical notes",
        "timestamp": datetime.now().isoformat(),
        "patient_info": {
            "id": "patient-123",
            "scan_date": datetime.now().isoformat()
        }
    }

    # Send POST request
    response = client.post(
        "/api/v1/generate-report",
        json=report_request
    )

    # Should return 200 OK
    assert response.status_code == 200

    # Check content type is PDF
    assert response.headers["content-type"] == "application/pdf"

    # Check Content-Disposition header for attachment
    assert "attachment" in response.headers.get("content-disposition", "")

    # Check that response contains PDF data (starts with PDF magic bytes)
    assert response.content.startswith(b"%PDF")

    # Check that response has content
    assert len(response.content) > 0


def test_generate_report_validates_request_body():
    """Test that the generate-report endpoint validates the request body."""
    # Send POST request with invalid/missing body
    response = client.post(
        "/api/v1/generate-report",
        json={}
    )

    # Should return 422 Unprocessable Entity (validation error)
    assert response.status_code == 422

    # Check error response structure
    data = response.json()
    assert "detail" in data
