"""
Image validation and preprocessing utilities for DermaVision API.
"""
import io
import numpy as np
from PIL import Image
from typing import Any

from app.core.constants import (
    MAX_FILE_SIZE_BYTES,
    ALLOWED_IMAGE_TYPES,
    MODEL_INPUT_SIZE,
)


class ImageValidationError(Exception):
    """Exception raised for image validation errors."""
    pass


def validate_image(image_bytes: bytes, content_type: str) -> None:
    """
    Validate uploaded image data.

    Args:
        image_bytes: Raw image file bytes
        content_type: MIME type of the uploaded file

    Raises:
        ImageValidationError: If validation fails for any reason
    """
    # Check file size
    if len(image_bytes) > MAX_FILE_SIZE_BYTES:
        raise ImageValidationError(
            f"File size exceeds maximum allowed size of {MAX_FILE_SIZE_BYTES} bytes"
        )

    # Check content type
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise ImageValidationError(
            f"Invalid content type: {content_type}. "
            f"Allowed types: {', '.join(ALLOWED_IMAGE_TYPES)}"
        )

    # Try to open the image to verify it's valid
    try:
        image = Image.open(io.BytesIO(image_bytes))
        image.verify()  # Verify that it is a valid image
    except Exception as e:
        raise ImageValidationError(f"Cannot open image: {str(e)}")


def preprocess_image(image_bytes: bytes) -> np.ndarray:
    """
    Preprocess image for model inference.

    Steps:
    1. Open image from bytes
    2. Convert to RGB (if not already)
    3. Resize to MODEL_INPUT_SIZE (28x28)
    4. Normalize pixel values to [0, 1]
    5. Add batch dimension

    Args:
        image_bytes: Raw image file bytes

    Returns:
        Preprocessed image array with shape (1, 28, 28, 3)
    """
    # Open image
    image = Image.open(io.BytesIO(image_bytes))

    # Convert to RGB (handles RGBA, grayscale, etc.)
    image = image.convert("RGB")

    # Resize to model input size
    image = image.resize(MODEL_INPUT_SIZE, Image.Resampling.LANCZOS)

    # Convert to numpy array
    img_array = np.array(image, dtype=np.float32)

    # Normalize to [0, 1]
    img_array = img_array / 255.0

    # Add batch dimension
    img_array = np.expand_dims(img_array, axis=0)

    return img_array
