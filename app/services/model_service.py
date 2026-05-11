"""
Model service for loading and running inference with the skin cancer detection model.
"""
import os
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
from tensorflow import keras

from app.core.constants import CLASSES


class ModelService:
    """
    Singleton service for loading and running inference with the ML model.

    This service ensures the model is loaded only once and shared across the application.
    """

    _instance = None
    _initialized = False

    def __new__(cls):
        """Singleton pattern implementation."""
        if cls._instance is None:
            cls._instance = super(ModelService, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """Initialize the model service."""
        if not ModelService._initialized:
            self._initialize()
            ModelService._initialized = True

    def _initialize(self):
        """Initialize the service and load the model."""
        self.model = None
        self.is_loaded = False
        self._load_model()

    def _load_model(self):
        """Load the trained model from disk."""
        try:
            # Get the project root directory
            current_dir = Path(__file__).resolve().parent
            project_root = current_dir.parent.parent
            model_path = project_root / "ml_model" / "best_model.h5"

            if not model_path.exists():
                raise FileNotFoundError(f"Model file not found at {model_path}")

            # Load the model
            self.model = keras.models.load_model(str(model_path))
            self.is_loaded = True

        except Exception as e:
            self.is_loaded = False
            raise RuntimeError(f"Failed to load model: {str(e)}") from e

    def get_class_info(self, class_index: int) -> Optional[Dict[str, str]]:
        """
        Get information about a specific class.

        Args:
            class_index: Index of the class (0-6)

        Returns:
            Dictionary containing class information or None if invalid index
        """
        return CLASSES.get(class_index)

    def predict(self, preprocessed_image: np.ndarray) -> Dict:
        """
        Run inference on a preprocessed image.

        Args:
            preprocessed_image: Preprocessed image array (28x28x3)

        Returns:
            Dictionary containing:
                - class_index: Index of predicted class
                - confidence: Confidence score of prediction
                - all_probabilities: List of probabilities for all classes
                - class_info: Information about the predicted class
        """
        if not self.is_loaded:
            raise RuntimeError("Model is not loaded")

        # Add batch dimension if needed
        if preprocessed_image.ndim == 3:
            preprocessed_image = np.expand_dims(preprocessed_image, axis=0)

        # Run inference
        predictions = self.model.predict(preprocessed_image, verbose=0)

        # Get probabilities (flatten to 1D array)
        probabilities = predictions[0]
        all_probabilities: List[float] = probabilities.tolist()

        # Get the predicted class (highest probability)
        class_index: int = int(np.argmax(probabilities))
        confidence: float = float(probabilities[class_index])

        # Get class information
        class_info = self.get_class_info(class_index)

        return {
            "class_index": class_index,
            "confidence": confidence,
            "all_probabilities": all_probabilities,
            "class_info": class_info
        }
