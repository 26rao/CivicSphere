
import logging
import os

from ml.duplicate import check_duplicate as duplicate_check
from ml.image_validator import validate_image as image_check

logger = logging.getLogger(__name__)


# ── Duplicate Detection ───────────────────────────────────────────────────────
def check_duplicate(text: str, image_path: str | None = None) -> dict:
    
    logger.debug("check_duplicate integration called (text len=%d)", len(text))
    # This function keeps the legacy shape and is intentionally safe.
    # Actual DB-aware duplicate resolution is done in the API view.
    result = duplicate_check(text, [])
    return {
        "is_duplicate": result.get("is_duplicate", False),
        "duplicate_of": None,
        "similarity_score": float(result.get("score", 0.0)),
    }


# ── Image Validation ──────────────────────────────────────────────────────────
def validate_image(image_path: str) -> dict:

    if not image_path or not os.path.exists(image_path):
        return {
            "valid": False,
            "label": "no_image",
            "confidence": 0.0,
            "message": "No image provided or file not found.",
        }

    logger.debug("validate_image integration called (path=%s)", image_path)
    return image_check(image_path)
