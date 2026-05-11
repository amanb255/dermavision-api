"""
Constants for the DermaVision API.
"""
from typing import Dict, Set, Tuple

# Skin cancer classes
CLASSES: Dict[int, Dict[str, str]] = {
    0: {
        "name": "actinic keratoses and intraepithelial carcinomae",
        "display_name": "Actinic Keratoses (Pre-cancerous)",
        "severity": "medium",
        "description": "Actinic keratosis also known as solar keratosis or senile keratosis are names given to intraepithelial keratinocyte dysplasia. As such they are a pre-malignant lesion or in situ squamous cell carcinomas and thus a malignant lesion."
    },
    1: {
        "name": "basal cell carcinoma",
        "display_name": "Basal Cell Carcinoma (Cancer)",
        "severity": "high",
        "description": "Basal cell carcinoma is a type of skin cancer. Basal cell carcinoma begins in the basal cells — a type of cell within the skin that produces new skin cells as old ones die off. Basal cell carcinoma often appears as a slightly transparent bump on the skin, though it can take other forms. Basal cell carcinoma occurs most often on areas of the skin that are exposed to the sun, such as your head and neck."
    },
    2: {
        "name": "benign keratosis-like lesions",
        "display_name": "Benign Keratosis (Non-Cancerous)",
        "severity": "low",
        "description": "Benign lichenoid keratosis (BLK) usually presents as a solitary lesion that occurs predominantly on the trunk and upper extremities in middle-aged women. The pathogenesis of BLK is unclear; however, it has been suggested that BLK may be associated with the inflammatory stage of regressing solar lentigo."
    },
    3: {
        "name": "dermatofibroma",
        "display_name": "Dermatofibroma (Non-Cancerous)",
        "severity": "low",
        "description": "Dermatofibromas are small, noncancerous (benign) skin growths that can develop anywhere on the body but most often appear on the lower legs, upper arms or upper back. These nodules are common in adults but are rare in children. They can be pink, gray, red or brown in color and may change color over the years. They are firm and often feel like a stone under the skin."
    },
    4: {
        "name": "melanocytic nevi",
        "display_name": "Melanocytic Nevi (Non-Cancerous)",
        "severity": "low",
        "description": "A melanocytic nevus (also known as nevocytic nevus, nevus-cell nevus and commonly as a mole) is a type of melanocytic tumor that contains nevus cells. Some sources equate the term mole with 'melanocytic nevus', but there are also sources that equate the term mole with any nevus form."
    },
    5: {
        "name": "pyogenic granulomas and hemorrhage",
        "display_name": "Pyogenic Granulomas (Can Lead to Cancer)",
        "severity": "medium",
        "description": "Pyogenic granulomas are skin growths that are small, round, and usually bloody red in color. They tend to bleed because they contain a large number of blood vessels. They're also known as lobular capillary hemangioma or granuloma telangiectaticum."
    },
    6: {
        "name": "melanoma",
        "display_name": "Melanoma (Cancer)",
        "severity": "high",
        "description": "Melanoma, the most serious type of skin cancer, develops in the cells (melanocytes) that produce melanin — the pigment that gives your skin its color. Melanoma can also form in your eyes and, rarely, inside your body, such as in your nose or throat. The exact cause of all melanomas isn't clear, but exposure to ultraviolet (UV) radiation from sunlight or tanning lamps and beds increases your risk of developing melanoma."
    }
}

# File upload constraints
MAX_FILE_SIZE_MB: int = 5
MAX_FILE_SIZE_BYTES: int = MAX_FILE_SIZE_MB * 1024 * 1024  # Convert MB to bytes
ALLOWED_IMAGE_TYPES: Set[str] = {"image/jpeg", "image/jpg", "image/png"}

# Model configuration
MODEL_INPUT_SIZE: Tuple[int, int] = (28, 28)
