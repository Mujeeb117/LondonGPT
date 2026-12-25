"""Optional semantic retrieval with a lightweight TF-IDF fallback."""
import logging
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

log = logging.getLogger(__name__)
MODEL = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def index():
    p = Path(__file__).resolve().parents[1] / "docs" / "methodology.md"
    chunks = []
    for block in p.read_text(encoding="utf-8").split("\n## ")[1:]:
        title, _, body = block.partition("\n")
        chunks.append((title, body.strip()))
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
    matrix = vectorizer.fit_transform([a + " " + b for a, b in chunks])
    return chunks, vectorizer, matrix


@lru_cache(maxsize=1)
def semantic_index():
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(MODEL, device="cpu", local_files_only=True)
        chunks, _, _ = index()
        vectors = np.asarray(model.encode(
            [a + " " + b for a, b in chunks],
            normalize_embeddings=True, show_progress_bar=False
        ))
        return model, vectors
    except Exception as exc:
        log.warning("Semantic index unavailable (%s); using TF-IDF", type(exc).__name__)
        return None


def search_with_method(q):
    chunks, vectorizer, matrix = index()
    method = "TF-IDF"
    scores = None
    if os.getenv("RAG_BACKEND", "tfidf").strip().lower() == "semantic":
        semantic = semantic_index()
        if semantic is not None:
            try:
                model, vectors = semantic
                query = np.asarray(model.encode([q], normalize_embeddings=True, show_progress_bar=False))
                candidate = (vectors @ query[0]).reshape(-1)
                if len(candidate) != len(chunks) or not np.isfinite(candidate).all():
                    raise ValueError("Invalid semantic scores")
                scores = candidate
                method = "Semantic embeddings (MiniLM)"
            except Exception as exc:
                log.warning("Semantic query failed (%s); using TF-IDF", type(exc).__name__)
    if scores is None:
        scores = cosine_similarity(vectorizer.transform([q]), matrix)[0]
    hits = [
        {"topic": chunks[i][0], "text": chunks[i][1],
         "score": round(float(scores[i]), 3), "source": "/docs/methodology"}
        for i in scores.argsort()[::-1][:3] if scores[i] > 0
    ]
    return hits, method


def search(q):
    return search_with_method(q)[0]
