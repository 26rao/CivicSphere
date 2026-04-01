
import logging
import os
import threading
from pathlib import Path

logger = logging.getLogger(__name__)

_MODEL = None
_LOAD_LOCK = threading.Lock()
_TF_UNAVAILABLE = False

# Project-writable cache (avoids ~/.keras permission / multi-process races on some setups)
_KERAS_HOME = Path(__file__).resolve().parent / ".keras_cache"


def _tf_enabled() -> bool:
   
    return os.getenv("CIVICSPHERE_USE_TF_IMAGE", "0").strip().lower() in (
        "1",
        "true",
        "yes",
        "on",
    )


def _load_model():
    global _MODEL, _TF_UNAVAILABLE
    if _TF_UNAVAILABLE:
        return None
    if not _tf_enabled():
        return None
    if _MODEL is not None:
        return _MODEL

    with _LOAD_LOCK:
        if _MODEL is not None:
            return _MODEL
        _KERAS_HOME.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("KERAS_HOME", str(_KERAS_HOME))
        # Keep weight downloads inside the project tree
        try:
            import tensorflow as tf

            _MODEL = tf.keras.applications.MobileNetV2(weights="imagenet")
            logger.info("MobileNetV2 loaded for image validation.")
        except Exception as exc:
            logger.warning(
                "MobileNetV2 unavailable (%s); using heuristic image validation.",
                exc,
            )
            _TF_UNAVAILABLE = True
            _MODEL = None
    return _MODEL


def _map_label_to_civic(decoded_label: str) -> str:
    label = decoded_label.lower()
    if any(k in label for k in ["water", "fountain", "dam", "pipe"]):
        return "Water"
    if any(k in label for k in ["trash", "garbage", "bin", "waste"]):
        return "Garbage"
    if any(k in label for k in ["wire", "pole", "electric", "switch"]):
        return "Electricity"
    return "Others"


def _heuristic_validate(img_file: str) -> dict:
    name = os.path.basename(img_file).lower()
    if any(k in name for k in ["water", "leak", "pipe", "flood"]):
        label = "Water"
    elif any(k in name for k in ["garbage", "waste", "trash"]):
        label = "Garbage"
    elif any(k in name for k in ["electric", "wire", "pole", "spark"]):
        label = "Electricity"
    else:
        label = "Others"
    return {
        "valid": label != "Others",
        "label": label,
        "confidence": 0.55 if label != "Others" else 0.35,
        "message": "Heuristic validation (TensorFlow not used or unavailable).",
        "method": "heuristic_fallback",
    }


def validate_image(img_file: str) -> dict:
    if not img_file or not os.path.exists(img_file):
        return {
            "valid": False,
            "label": "Others",
            "confidence": 0.0,
            "message": "Image file not found.",
            "method": "none",
        }

    model = _load_model()
    if model is None:
        return _heuristic_validate(img_file)

    try:
        import numpy as np
        import tensorflow as tf
        from tensorflow.keras.preprocessing import image

        img = image.load_img(img_file, target_size=(224, 224))
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)
        img_array = tf.keras.applications.mobilenet_v2.preprocess_input(img_array)

        preds = model.predict(img_array, verbose=0)
        decoded = tf.keras.applications.mobilenet_v2.decode_predictions(preds, top=1)
        decoded_label = decoded[0][0][1]
        confidence = float(decoded[0][0][2])
        civic_label = _map_label_to_civic(decoded_label)

        return {
            "valid": civic_label != "Others",
            "label": civic_label,
            "confidence": confidence,
            "message": f"CNN predicted '{decoded_label}' and mapped to '{civic_label}'.",
            "method": "mobilenetv2",
        }
    except Exception as exc:
        logger.warning("Image inference failed (%s); using heuristic.", exc)
        return _heuristic_validate(img_file)
