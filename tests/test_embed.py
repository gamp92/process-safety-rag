import numpy as np
import pytest

from process_safety_rag.embed import VectorIndex, build_vectors, load_vectors
from process_safety_rag.ingest import Chunk
from process_safety_rag.retrieve import BM25Index, HybridIndex


class FakeEmbedder:
    """Two axes: how much a text is about cooling, and about fire."""

    def passages(self, texts: list[str]) -> np.ndarray:
        cooling = ("chiller", "heat exchanger")
        rows = [
            [any(w in t for w in cooling), "fire" in t or "burn" in t] for t in texts
        ]
        vectors = np.array(rows, dtype=np.float32) + 0.01
        return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)

    def query(self, text: str) -> np.ndarray:
        return self.passages([text])[0]


def make_chunk(report_id: str, text: str, n: int = 0) -> Chunk:
    return Chunk(f"{report_id}:p1:c{n}", report_id, report_id, 1, text, "u")


CHUNKS = [
    make_chunk("fire", "tank fire"),
    make_chunk("tesoro", "heat exchanger fouling"),
    make_chunk("word", "chiller"),
]


def vector_index(chunks: list[Chunk]) -> VectorIndex:
    embedder = FakeEmbedder()
    vectors = embedder.passages([c.text for c in chunks])
    return VectorIndex(chunks, vectors, embedder)


def test_semantic_search_finds_a_synonym_that_bm25_misses():
    assert BM25Index(CHUNKS[:2]).search("chiller") == []
    [(best, _), *_] = vector_index(CHUNKS[:2]).search("chiller")
    assert best.report_id == "tesoro"


def test_hybrid_puts_first_the_chunk_both_searches_like():
    index = HybridIndex([BM25Index(CHUNKS), vector_index(CHUNKS)])
    ids = [c.report_id for c, _ in index.search("chiller")]
    assert ids[0] == "word"
    assert "tesoro" in ids


def test_hybrid_caps_chunks_per_report():
    chunks = [make_chunk("a", "chiller", n) for n in range(5)]
    index = HybridIndex([BM25Index(chunks), vector_index(chunks)])
    assert len(index.search("chiller", max_per_report=2)) == 2


def test_vectors_round_trip_in_chunk_order(tmp_path):
    path = tmp_path / "vectors.npz"
    build_vectors(CHUNKS, FakeEmbedder(), path)
    expected = FakeEmbedder().passages([c.text for c in CHUNKS])
    assert np.allclose(load_vectors(CHUNKS, path), expected)


def test_stale_vectors_are_refused(tmp_path):
    path = tmp_path / "vectors.npz"
    build_vectors(CHUNKS, FakeEmbedder(), path)
    with pytest.raises(ValueError, match="out of date"):
        load_vectors(CHUNKS[:2], path)
