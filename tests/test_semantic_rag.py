import numpy as np
from londongpt import rag, engine


def test_tfidf_default(monkeypatch):
    monkeypatch.setenv("RAG_BACKEND", "tfidf")
    hits, method = rag.search_with_method("housing model validation")
    assert method == "TF-IDF"
    assert hits[0]["topic"] == "Housing model and evaluation"


def test_semantic_selection(monkeypatch):
    monkeypatch.setenv("RAG_BACKEND", "semantic")
    chunks, _, _ = rag.index()
    vectors = np.eye(len(chunks))
    target = next(i for i, (title, _) in enumerate(chunks) if title == "Housing model and evaluation")
    class FakeModel:
        def encode(self, *args, **kwargs):
            return vectors[target:target+1]
    monkeypatch.setattr(rag, "semantic_index", lambda: (FakeModel(), vectors))
    hits, method = rag.search_with_method("unseen paraphrase")
    assert method.startswith("Semantic embeddings")
    assert hits[0]["topic"] == "Housing model and evaluation"
    result = engine.ask("unseen paraphrase", category="knowledge")["results"][0]
    assert result["retrieval_method"] == method
    assert method in result["summary"]


def test_semantic_fallback(monkeypatch):
    monkeypatch.setenv("RAG_BACKEND", "semantic")
    monkeypatch.setattr(rag, "semantic_index", lambda: None)
    hits, method = rag.search_with_method("housing model validation")
    assert method == "TF-IDF"
    assert hits[0]["topic"] == "Housing model and evaluation"
