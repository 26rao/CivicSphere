"""
ml/stubs.py
-----------
Integration stubs for Adya's ML modules:
  • Duplicate Detection
  • Image Classification / Validation

These functions return safe default values right now.
When Adya finalises her layer, replace the body of each function with:
  - A direct Python import  (if running as a monorepo)
  - An HTTP request         (if running as separate services)
"""
import logging
import os

logger = logging.getLogger(__name__)


# ── Duplicate Detection ───────────────────────────────────────────────────────
def check_duplicate(text: str, image_path: str | None = None) -> dict:
    """
    Check whether the complaint is a duplicate of an existing one.

    Args:
        text:       Complaint description to check.
        image_path: Optional path to the uploaded image.

    Returns:
        {
            "is_duplicate": bool,
            "duplicate_of": str | None,   # UUID of the original complaint
            "similarity_score": float,    # 0.0 – 1.0
        }

    --- STUB ---
    Replace this body with Adya's duplicate detection call.

    Example (HTTP):
        import requests
        resp = requests.post(
            "http://localhost:8001/api/check-duplicate/",
            json={"text": text}
        )
        return resp.json()

    Example (direct import):
        from adya_ml.duplicate import detect_duplicate
        return detect_duplicate(text, image_path)
    """
    logger.debug("check_duplicate stub called (text len=%d)", len(text))
    return {
        "is_duplicate": False,
        "duplicate_of": None,
        "similarity_score": 0.0,
    }


# ── Image Validation ──────────────────────────────────────────────────────────
def validate_image(image_path: str) -> dict:
    """
    Validate and classify an uploaded complaint image.

    Args:
        image_path: Filesystem path to the uploaded image.

    Returns:
        {
            "valid": bool,        # True if image is relevant to a civic issue
            "label": str,         # e.g. "pothole", "garbage", "flood"
            "confidence": float,  # 0.0 – 1.0
            "message": str,       # human-readable description
        }

    --- STUB ---
    Replace this body with Adya's image classification call.
    """
    if not image_path or not os.path.exists(image_path):
        return {
            "valid": False,
            "label": "no_image",
            "confidence": 0.0,
            "message": "No image provided or file not found.",
        }

    logger.debug("validate_image stub called (path=%s)", image_path)
    return {
        "valid": True,
        "label": "civic_issue",
        "confidence": 0.95,
        "message": "Image accepted (stub validation).",
    }
