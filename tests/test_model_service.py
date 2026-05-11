"""
Tests for the ModelService.
"""
import numpy as np
import pytest

from app.services.model_service import ModelService


class TestModelService:
    """Test cases for ModelService."""

    def test_model_service_loads_successfully(self):
        """Test that ModelService loads the model successfully."""
        service = ModelService()
        assert service is not None
        assert service.is_loaded is True
        assert service.model is not None

    def test_model_service_get_class_info(self):
        """Test get_class_info returns correct information for valid index."""
        service = ModelService()
        class_info = service.get_class_info(0)

        assert class_info is not None
        assert "name" in class_info
        assert "display_name" in class_info
        assert "severity" in class_info
        assert "description" in class_info
        assert class_info["name"] == "actinic keratoses and intraepithelial carcinomae"

    def test_model_service_get_class_info_invalid_index(self):
        """Test get_class_info returns None for invalid index."""
        service = ModelService()
        class_info = service.get_class_info(99)
        assert class_info is None

        class_info = service.get_class_info(-1)
        assert class_info is None

    def test_model_service_predict_returns_probabilities(self):
        """Test predict returns probabilities for all 7 classes."""
        service = ModelService()

        # Create a dummy preprocessed image (28x28x3)
        dummy_image = np.random.rand(28, 28, 3).astype(np.float32)

        result = service.predict(dummy_image)

        assert result is not None
        assert "class_index" in result
        assert "confidence" in result
        assert "all_probabilities" in result
        assert "class_info" in result

        # Check that we have probabilities for all 7 classes
        assert len(result["all_probabilities"]) == 7

        # Probabilities should sum to approximately 1.0
        assert abs(sum(result["all_probabilities"]) - 1.0) < 0.01

    def test_model_service_predict_returns_highest_confidence(self):
        """Test predict returns the class with highest confidence."""
        service = ModelService()

        # Create a dummy preprocessed image (28x28x3)
        dummy_image = np.random.rand(28, 28, 3).astype(np.float32)

        result = service.predict(dummy_image)

        # The predicted class should have the highest probability
        predicted_prob = result["all_probabilities"][result["class_index"]]
        max_prob = max(result["all_probabilities"])

        assert predicted_prob == max_prob
        assert result["confidence"] == max_prob

        # Verify class_index is within valid range
        assert 0 <= result["class_index"] <= 6
