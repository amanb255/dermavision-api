"""
Tests for PDF generation service.
"""
import base64
import io
from datetime import datetime

import pytest
from PIL import Image

from app.services.pdf_service import PDFService


def create_base64_image():
    """Helper function to create a base64 encoded test image."""
    # Create a simple 100x100 RGB image
    img = Image.new('RGB', (100, 100), color='red')
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    img_bytes = buffer.read()
    return base64.b64encode(img_bytes).decode('utf-8')


class TestPDFGeneration:
    """Test cases for PDF generation service."""

    def test_pdf_service_generates_pdf(self):
        """Test that PDFService generates a valid PDF document."""
        service = PDFService()

        # Create test report data
        report_data = {
            "report_id": "TEST123",
            "patient_name": "John Doe",
            "patient_age": 45,
            "timestamp": datetime.now().isoformat(),
            "image": create_base64_image(),
            "prediction": {
                "class_name": "melanoma",
                "display_name": "Melanoma",
                "confidence": 0.85,
                "severity": "high",
                "all_probabilities": [0.02, 0.03, 0.85, 0.04, 0.03, 0.02, 0.01],
                "class_names": [
                    "actinic keratoses",
                    "basal cell carcinoma",
                    "melanoma",
                    "benign keratosis",
                    "dermatofibroma",
                    "melanocytic nevi",
                    "vascular lesions"
                ],
                "description": "A serious form of skin cancer."
            },
            "notes": "Patient has family history of skin cancer."
        }

        pdf_bytes = service.generate_report(report_data)

        # Verify PDF was generated
        assert pdf_bytes is not None
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0

        # Check for PDF header
        assert pdf_bytes.startswith(b'%PDF')

    def test_pdf_service_handles_missing_notes(self):
        """Test that PDFService handles missing notes field gracefully."""
        service = PDFService()

        # Create test report data without notes
        report_data = {
            "report_id": "TEST456",
            "patient_name": "Jane Smith",
            "patient_age": 32,
            "timestamp": datetime.now().isoformat(),
            "image": create_base64_image(),
            "prediction": {
                "class_name": "benign keratosis",
                "display_name": "Benign Keratosis",
                "confidence": 0.92,
                "severity": "low",
                "all_probabilities": [0.01, 0.02, 0.02, 0.92, 0.01, 0.01, 0.01],
                "class_names": [
                    "actinic keratoses",
                    "basal cell carcinoma",
                    "melanoma",
                    "benign keratosis",
                    "dermatofibroma",
                    "melanocytic nevi",
                    "vascular lesions"
                ],
                "description": "A non-cancerous skin growth."
            }
            # No notes field
        }

        pdf_bytes = service.generate_report(report_data)

        # Should still generate valid PDF
        assert pdf_bytes is not None
        assert isinstance(pdf_bytes, bytes)
        assert pdf_bytes.startswith(b'%PDF')

    def test_pdf_service_decode_base64_image(self):
        """Test that _decode_base64_image correctly decodes base64 image data."""
        service = PDFService()

        # Create a test base64 image
        base64_img = create_base64_image()

        # Decode it
        decoded_img = service._decode_base64_image(base64_img)

        # Verify it's a PIL Image
        assert decoded_img is not None
        assert isinstance(decoded_img, Image.Image)
        assert decoded_img.size == (100, 100)
        assert decoded_img.mode == 'RGB'
