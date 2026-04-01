
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

_SBERT_MODEL = None


def _load_sbert_model():
    global _SBERT_MODEL
    if _SBERT_MODEL is not None:
        return _SBERT_MODEL
    try:
        from sentence_transformers import SentenceTransformer
    except Exception:
        return None
    _SBERT_MODEL = SentenceTransformer("all-MiniLM-L6-v2")
    return _SBERT_MODEL


def _score_with_sbert(new_text: str, existing_texts: list[str]) -> tuple[int, float]:
    model = _load_sbert_model()
    if model is None:
        return -1, 0.0
    existing_embeddings = model.encode(existing_texts)
    new_embedding = model.encode([new_text])
    scores = cosine_similarity(new_embedding, existing_embeddings)[0]
    best_idx = int(scores.argmax())
    return best_idx, float(scores[best_idx])


def _score_with_tfidf(new_text: str, existing_texts: list[str]) -> tuple[int, float]:
    corpus = existing_texts + [new_text]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, max_features=5000)
    matrix = vectorizer.fit_transform(corpus)
    scores = cosine_similarity(matrix[-1], matrix[:-1])[0]
    best_idx = int(scores.argmax())
    return best_idx, float(scores[best_idx])


def check_duplicate(new_text: str, existing_texts: list[str], threshold: float = 0.8) -> dict:
    cleaned_new = (new_text or "").strip()
    cleaned_existing = [t.strip() for t in existing_texts if (t or "").strip()]
    if not cleaned_new or not cleaned_existing:
        return {"is_duplicate": False, "score": 0.0, "index": None, "method": "none"}

    best_idx, best_score = _score_with_sbert(cleaned_new, cleaned_existing)
    method = "sbert"
    if best_idx < 0:
        best_idx, best_score = _score_with_tfidf(cleaned_new, cleaned_existing)
        method = "tfidf_fallback"

    return {
        "is_duplicate": bool(best_score >= threshold),
        "score": best_score,
        "index": best_idx,
        "method": method,
    }