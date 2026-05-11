"""
Tests for image processing utilities.
"""
import io
import pytest
import numpy as np
from PIL import Image

from app.utils.image_processing import (
    ImageValidationError,
    validate_image,
    preprocess_image,
)
from app.core.constants import MAX_FILE_SIZE_BYTES, MODEL_INPUT_SIZE


class TestValidateImage:
    """Tests for the validate_image function."""

    def test_validate_valid_png_image(self):
        """Test validation of a valid PNG image."""
        # Create a simple PNG image
        img = Image.new("RGB", (100, 100), color="red")
        img_bytes = io.BytesIO()
        img.save(img_bytes, format="PNG")
        img_bytes = img_bytes.getvalue()

        # Should not raise an exception
        validate_image(img_bytes, "image/png")

    def test_validate_valid_jpeg_image(self):
        """Test validation of a valid JPEG image."""
        # Create a simple JPEG image
        img = Image.new("RGB", (100, 100), color="blue")
        img_bytes = io.BytesIO()
        img.save(img_bytes, format="JPEG")
        img_bytes = img_bytes.getvalue()

        # Should not raise an exception
        validate_image(img_bytes, "image/jpeg")

    def test_validate_invalid_content_type(self):
        """Test validation rejects invalid content types."""
        # Create a PNG image but claim it's a GIF
        img = Image.new("RGB", (100, 100), color="green")
        img_bytes = io.BytesIO()
        img.save(img_bytes, format="PNG")
        img_bytes = img_bytes.getvalue()

        with pytest.raises(ImageValidationError, match="Invalid content type"):
            validate_image(img_bytes, "image/gif")

    def test_validate_corrupted_image_data(self):
        """Test validation rejects corrupted image data."""
        # Create invalid/corrupted image data
        corrupted_data = b"This is not an image"

        with pytest.raises(ImageValidationError, match="Cannot open image"):
            validate_image(corrupted_data, "image/png")

    def test_validate_oversized_image(self):
        """Test validation rejects images larger than MAX_FILE_SIZE_BYTES."""
        # Create image data that exceeds the size limit
        oversized_data = b"x" * (MAX_FILE_SIZE_BYTES + 1)

        with pytest.raises(ImageValidationError, match="File size exceeds"):
            validate_image(oversized_data, "image/png")


class TestPreprocessImage:
    """Tests for the preprocess_image function."""

    def test_preprocess_resizes_image(self):
        """Test that preprocessing resizes image to MODEL_INPUT_SIZE."""
        # Create a 100x100 image
        img = Image.new("RGB", (100, 100), color="red")
        img_bytes = io.BytesIO()
        img.save(img_bytes, format="PNG")
        img_bytes = img_bytes.getvalue()

        # Preprocess and check dimensions
        result = preprocess_image(img_bytes)
        # Result shape should be (1, 28, 28, 3) - batch, height, width, channels
        assert result.shape == (1, MODEL_INPUT_SIZE[0], MODEL_INPUT_SIZE[1], 3)

    def test_preprocess_normalizes_pixel_values(self):
        """Test that preprocessing normalizes pixel values to [0, 1]."""
        # Create an image with known pixel values
        img = Image.new("RGB", (50, 50), color=(255, 255, 255))  # White
        img_bytes = io.BytesIO()
        img.save(img_bytes, format="PNG")
        img_bytes = img_bytes.getvalue()

        # Preprocess and check normalization
        result = preprocess_image(img_bytes)
        # All values should be between 0 and 1
        assert np.all(result >= 0.0)
        assert np.all(result <= 1.0)

    def test_preprocess_keeps_rgb(self):
        """Test that preprocessing keeps RGB format."""
        # Create a colored image
        img = Image.new("RGB", (50, 50), color=(128, 64, 32))
        img_bytes = io.BytesIO()
        img.save(img_bytes, format="PNG")
        img_bytes = img_bytes.getvalue()

        # Preprocess and check output has 3 channels (RGB)
        result = preprocess_image(img_bytes)
        # Last dimension should be 3 (RGB)
        assert result.shape[-1] == 3

    def test_preprocess_adds_batch_dimension(self):
        """Test that preprocessing adds batch dimension."""
        # Create a simple image
        img = Image.new("RGB", (50, 50), color="blue")
        img_bytes = io.BytesIO()
        img.save(img_bytes, format="PNG")
        img_bytes = img_bytes.getvalue()

        # Preprocess and check batch dimension
        result = preprocess_image(img_bytes)
        # First dimension should be 1 (batch size)
        assert result.shape[0] == 1
