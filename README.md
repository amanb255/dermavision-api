# DermaVision API

AI-powered skin cancer detection API using deep learning for analyzing dermatological images. This backend service provides accurate classification of skin lesions across 7 different categories using a trained Convolutional Neural Network (CNN).

## Features

- Real-time skin lesion classification using deep learning
- 7-class classification including melanoma, basal cell carcinoma, and benign conditions
- Image validation and preprocessing pipeline
- PDF report generation with detailed analysis
- RESTful API with comprehensive error handling
- CORS support for cross-origin requests
- Health monitoring endpoint
- Type-safe request/response models with Pydantic
- Comprehensive test coverage

## Tech Stack

- **Framework**: FastAPI 0.109.0
- **Server**: Uvicorn with standard extras
- **Machine Learning**: TensorFlow 2.15.0
- **Image Processing**: Pillow 10.3.0, NumPy 1.26.3
- **PDF Generation**: ReportLab 4.0.9
- **Configuration**: Pydantic Settings 2.1.0, python-dotenv 1.0.0
- **Testing**: Pytest 7.4.4, pytest-asyncio 0.23.3, HTTPX 0.26.0
- **Python**: 3.11+

## API Endpoints

### Health Check

**GET** `/api/v1/health`

Returns API status and model information.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-05-07T10:30:00",
  "api_version": "1.0.0",
  "model": {
    "name": "DermaVision CNN",
    "version": "1.0"
  }
}
```

### Predict Skin Lesion

**POST** `/api/v1/predict`

Analyzes an uploaded image and returns skin cancer classification.

**Request:**
- Content-Type: `multipart/form-data`
- Body: `file` (JPEG/PNG image, max 5MB)

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "class_index": 6,
    "class_name": "melanoma",
    "display_name": "Melanoma (Cancer)",
    "confidence": 0.89,
    "all_probabilities": [0.02, 0.01, 0.03, 0.01, 0.02, 0.02, 0.89],
    "description": "Melanoma, the most serious type of skin cancer...",
    "severity": "high",
    "timestamp": "2026-05-07T10:30:00"
  },
  "error": null
}
```

**Error Response (400/500):**
```json
{
  "success": false,
  "data": null,
  "error": "Invalid image format. Supported types: JPEG, PNG"
}
```

### Generate PDF Report

**POST** `/api/v1/generate-report`

Generates a detailed PDF report from prediction data.

**Request:**
```json
{
  "report_id": "report-123456",
  "prediction": {
    "class_index": 6,
    "class_name": "melanoma",
    "display_name": "Melanoma (Cancer)",
    "confidence": 0.89,
    "all_probabilities": [0.02, 0.01, 0.03, 0.01, 0.02, 0.02, 0.89],
    "description": "Melanoma description...",
    "severity": "high"
  },
  "image_data": "base64_encoded_image_string",
  "notes": "Optional additional notes",
  "timestamp": "2026-05-07T10:30:00",
  "patient_info": {
    "id": "patient-001",
    "scan_date": "2026-05-07T10:30:00"
  }
}
```

**Response:**
- Content-Type: `application/pdf`
- Body: PDF document binary

## Model Information

### Architecture
- **Model Type**: Convolutional Neural Network (CNN)
- **Framework**: TensorFlow/Keras
- **Input Shape**: 28x28x3 (RGB images)
- **Output Classes**: 7 categories

### Classification Classes

| Index | Class Name | Display Name | Severity |
|-------|-----------|--------------|----------|
| 0 | actinic keratoses and intraepithelial carcinomae | Actinic Keratoses (Pre-cancerous) | Medium |
| 1 | basal cell carcinoma | Basal Cell Carcinoma (Cancer) | High |
| 2 | benign keratosis-like lesions | Benign Keratosis (Non-Cancerous) | Low |
| 3 | dermatofibroma | Dermatofibroma (Non-Cancerous) | Low |
| 4 | melanocytic nevi | Melanocytic Nevi (Non-Cancerous) | Low |
| 5 | pyogenic granulomas and hemorrhage | Pyogenic Granulomas (Can Lead to Cancer) | Medium |
| 6 | melanoma | Melanoma (Cancer) | High |

### Dataset
- **Training Dataset**: HAM10000 (Human Against Machine with 10,000 training images)
- **Description**: Large collection of multi-source dermatoscopic images of common pigmented skin lesions

## Getting Started

### Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Virtual environment tool (venv, virtualenv, or conda)
- 2GB RAM minimum for model loading
- Trained model file (`ml_model/best_model.h5`)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd dermavision-api
```

2. Create and activate virtual environment:
```bash
# Create virtual environment
python -m venv venv

# Activate on macOS/Linux
source venv/bin/activate

# Activate on Windows
venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
# Copy example environment file
cp .env.example .env

# Edit .env file with your settings
```

### Environment Setup

Create a `.env` file in the project root with the following variables:

```env
# Environment (development, production)
ENVIRONMENT=development

# CORS settings - comma-separated origins
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000

# API settings
API_VERSION=1.0.0
```

### Running the Application

#### Development Mode

Start the server with auto-reload enabled:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

#### Production Mode

For production deployment:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

#### Access Documentation

FastAPI provides automatic interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Development

### Code Structure

```
dermavision-api/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── health.py       # Health check endpoint
│   │       └── predictions.py  # Prediction & report endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py          # Configuration management
│   │   └── constants.py       # Application constants
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py         # Pydantic request/response models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── model_service.py   # ML model inference
│   │   └── pdf_service.py     # PDF report generation
│   └── utils/
│       ├── __init__.py
│       └── image_processing.py # Image validation & preprocessing
├── ml_model/
│   ├── best_model.h5          # Trained CNN model
│   └── model_info.json        # Model metadata
├── tests/
│   ├── __init__.py
│   ├── test_health.py
│   ├── test_predictions.py
│   ├── test_model_service.py
│   ├── test_image_processing.py
│   ├── test_pdf_generation.py
│   └── test_config.py
├── .env.example               # Example environment variables
├── .gitignore
├── Procfile                   # Render deployment config
├── pytest.ini                 # Pytest configuration
├── requirements.txt           # Python dependencies
├── README.md
└── DEPLOYMENT.md
```

### Running Tests

Run the complete test suite:

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_predictions.py

# Run with verbose output
pytest -v

# Run tests matching pattern
pytest -k "test_predict"
```

### Code Quality

The project follows Python best practices:

- Type hints for better code clarity
- Pydantic models for data validation
- Comprehensive error handling
- Async/await for non-blocking operations
- Modular architecture with separation of concerns

## Deployment

For detailed deployment instructions to Render or other platforms, see [DEPLOYMENT.md](DEPLOYMENT.md).

Quick deploy to Render:
1. Connect your GitHub repository
2. Set environment variables
3. Deploy with build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

## Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `ENVIRONMENT` | Application environment (development/production) | development | No |
| `ALLOWED_ORIGINS` | Comma-separated list of allowed CORS origins | localhost origins | Yes |
| `API_VERSION` | API version string | 1.0.0 | No |
| `PORT` | Server port (set by hosting platform) | 8000 | No (auto-set) |

## Project Structure Overview

The application follows a clean architecture pattern:

- **app/api**: API endpoints and route definitions
- **app/core**: Core configuration and constants
- **app/models**: Request/response schemas and data models
- **app/services**: Business logic and external service integrations
- **app/utils**: Utility functions and helpers
- **ml_model**: Machine learning model files and metadata
- **tests**: Comprehensive test suite

## License

This project is licensed under the MIT License. See LICENSE file for details.

---

**Note**: This is a medical AI demonstration project. Results should not be used as a substitute for professional medical diagnosis. Always consult with qualified healthcare professionals for medical decisions.
