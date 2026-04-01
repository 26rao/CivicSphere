"""
ml/classifier.py
----------------
Complaint Classification using TF-IDF + Logistic Regression.

Categories: Water | Garbage | Electricity | Road | Sewage | Other

The model is trained on a bootstrapped seed dataset on first import,
and the fitted artifacts are cached to ml/models/ as .pkl files so
subsequent imports are instant.
"""
import os
import pickle
import logging
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

logger = logging.getLogger(__name__)

# ── Paths ─────────────────────────────────────────────────────────────────────
ML_DIR = Path(__file__).resolve().parent
MODEL_PATH = ML_DIR / "models" / "classifier.pkl"

# ── Seed Training Data ────────────────────────────────────────────────────────
SEED_DATA = [
    # Water
    ("water pipe burst near block 4", "Water"),
    ("no water supply since morning", "Water"),
    ("water leaking from main line", "Water"),
    ("broken water pipeline on street", "Water"),
    ("contaminated water in tap", "Water"),
    ("water pressure is very low", "Water"),
    ("sewage water mixing in drinking water", "Water"),
    ("water tank overflowing continuously", "Water"),
    ("no water for two days in colony", "Water"),
    ("pipeline leakage causing flooding", "Water"),
    # Garbage
    ("garbage not collected for a week", "Garbage"),
    ("garbage dump near residential area", "Garbage"),
    ("waste pile up in front of building", "Garbage"),
    ("no dustbin in our locality", "Garbage"),
    ("overflowing garbage bins on main road", "Garbage"),
    ("trash scattered all over the lane", "Garbage"),
    ("sanitation workers not coming regularly", "Garbage"),
    ("solid waste disposal problem", "Garbage"),
    ("open dumps near school", "Garbage"),
    ("plastic waste burning in neighborhood", "Garbage"),
    # Electricity
    ("power outage in our area since last night", "Electricity"),
    ("street light not working at corner", "Electricity"),
    ("electricity wire hanging dangerously low", "Electricity"),
    ("transformer sparking and making noise", "Electricity"),
    ("frequent power cuts affecting work", "Electricity"),
    ("electric pole fallen on road", "Electricity"),
    ("no electricity in apartment block", "Electricity"),
    ("broken switch box causing short circuit risk", "Electricity"),
    ("overhead cable touching tree branches", "Electricity"),
    ("voltage fluctuation damaging appliances", "Electricity"),
    # Road
    ("large pothole causing accidents", "Road"),
    ("road full of potholes needs repair", "Road"),
    ("footpath broken and dangerous", "Road"),
    ("road cave-in near school", "Road"),
    ("speed breaker too high causing damage", "Road"),
    ("road flooding due to poor drainage", "Road"),
    ("traffic signal not working at junction", "Road"),
    ("divider broken on main highway", "Road"),
    ("road construction left open for months", "Road"),
    ("no street signs visible on bypass road", "Road"),
    # Sewage
    ("drain blocked causing overflow", "Sewage"),
    ("sewage smell from open drain", "Sewage"),
    ("manhole cover missing on main road", "Sewage"),
    ("drainage pipe choked in colony", "Sewage"),
    ("open sewage line near park", "Sewage"),
    ("toilet waste overflowing to street", "Sewage"),
    ("sewer blocked and water not draining", "Sewage"),
    ("drain cleaning needed urgently", "Sewage"),
    ("sewage water on road near market", "Sewage"),
    ("underground drainage broken under lane", "Sewage"),
    # Other
    ("stray dogs menace in locality", "Other"),
    ("illegal construction on public land", "Other"),
    ("noise pollution from nearby factory", "Other"),
    ("encroachment on footpath by vendor", "Other"),
    ("tree fallen blocking road entry", "Other"),
    ("public toilet not maintained", "Other"),
    ("abandoned vehicle parked for months", "Other"),
    ("park benches broken and unusable", "Other"),
    ("graffiti on public walls", "Other"),
    ("unauthorized billboard blocking view", "Other"),
]

# ── Pipeline ──────────────────────────────────────────────────────────────────
_pipeline: Pipeline | None = None


def _build_and_train() -> Pipeline:
    """Build a fresh TF-IDF + Logistic Regression pipeline and train it."""
    texts = [row[0] for row in SEED_DATA]
    labels = [row[1] for row in SEED_DATA]

    pipe = Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    max_features=5000,
                    sublinear_tf=True,
                ),
            ),
            (
                "clf",
                LogisticRegression(
                    max_iter=1000,
                    C=5.0,
                    solver="lbfgs",
                    multi_class="multinomial",
                    random_state=42,
                ),
            ),
        ]
    )
    pipe.fit(texts, labels)
    logger.info("Classifier trained on %d seed samples.", len(texts))
    return pipe


def _load_pipeline() -> Pipeline:
    """Load cached model or train from scratch and cache it."""
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    if MODEL_PATH.exists():
        try:
            with open(MODEL_PATH, "rb") as f:
                pipe = pickle.load(f)
            logger.info("Classifier loaded from cache: %s", MODEL_PATH)
            return pipe
        except Exception as exc:
            logger.warning("Could not load cached model (%s); retraining.", exc)

    pipe = _build_and_train()
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(pipe, f)
    logger.info("Classifier saved to cache: %s", MODEL_PATH)
    return pipe


def _get_pipeline() -> Pipeline:
    global _pipeline
    if _pipeline is None:
        _pipeline = _load_pipeline()
    return _pipeline


# ── Public API ────────────────────────────────────────────────────────────────
VALID_CATEGORIES = {"Water", "Garbage", "Electricity", "Road", "Sewage", "Other"}


def classify(text: str) -> str:
    """
    Classify a complaint text into one of the six civic categories.

    Args:
        text: Raw complaint description (or title + description combined).

    Returns:
        Category string: "Water" | "Garbage" | "Electricity" | "Road" | "Sewage" | "Other"
    """
    if not text or not text.strip():
        return "Other"

    pipe = _get_pipeline()
    prediction = pipe.predict([text.strip()])[0]
    return prediction if prediction in VALID_CATEGORIES else "Other"


def classify_with_confidence(text: str) -> dict:
    """
    Classify and return category + confidence scores.

    Returns:
        {
            "category": str,
            "confidence": float,
            "all_scores": {category: score, ...}
        }
    """
    if not text or not text.strip():
        return {"category": "Other", "confidence": 1.0, "all_scores": {}}

    pipe = _get_pipeline()
    proba = pipe.predict_proba([text.strip()])[0]
    classes = pipe.classes_

    scores = {cls: round(float(p), 4) for cls, p in zip(classes, proba)}
    best_idx = int(np.argmax(proba))

    return {
        "category": classes[best_idx],
        "confidence": round(float(proba[best_idx]), 4),
        "all_scores": scores,
    }


def retrain(extra_data: list[tuple[str, str]] | None = None) -> None:
    """
    Retrain the classifier, optionally adding extra labelled examples.
    extra_data: list of (text, category) tuples.
    """
    global _pipeline
    combined = SEED_DATA + (extra_data or [])

    pipe = Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=5000, sublinear_tf=True)),
            ("clf", LogisticRegression(max_iter=1000, C=5.0, solver="lbfgs", multi_class="multinomial", random_state=42)),
        ]
    )
    texts = [r[0] for r in combined]
    labels = [r[1] for r in combined]
    pipe.fit(texts, labels)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(pipe, f)

    _pipeline = pipe
    logger.info("Classifier retrained with %d total samples.", len(texts))
