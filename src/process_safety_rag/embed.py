"""Semantic search: chunks and query as vectors, compared by cosine similarity.

The model runs locally through ONNX: no API key, no cost per query, and the
same numbers on any machine. bge-small-en-v1.5 is small (67 MB) and reads up to
512 tokens, enough for our 220-word chunks.
"""

import hashlib
from pathlib import Path

import numpy as np

from process_safety_rag.catalog import DATA_DIR
from process_safety_rag.ingest import Chunk
from process_safety_rag.retrieve import cap_per_report

MODEL_NAME = "BAAI/bge-small-en-v1.5"
# The model card asks for this prefix on short queries, never on passages.
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
VECTORS_PATH = DATA_DIR / "processed" / "vectors.npz"


def fingerprint(chunks: list[Chunk]) -> str:
    """Changes whenever the text or the order of the chunks changes."""
    digest = hashlib.sha256(MODEL_NAME.encode())
    for chunk in chunks:
        digest.update(chunk.text.encode() + b"\0")
    return digest.hexdigest()


class Embedder:
    """Wraps the model, so tests can pass a fake one."""

    def __init__(self) -> None:
        from fastembed import TextEmbedding  # slow import, only when needed

        self.model = TextEmbedding(MODEL_NAME)

    def passages(self, texts: list[str]) -> np.ndarray:
        return np.array(list(self.model.embed(texts, batch_size=32)), dtype=np.float32)

    def query(self, text: str) -> np.ndarray:
        return self.passages([QUERY_PREFIX + text])[0]


def build_vectors(
    chunks: list[Chunk], embedder: Embedder, path: Path = VECTORS_PATH
) -> None:
    """Embed every chunk and save the vectors next to the chunks."""
    # Similar lengths together: less padding, so the model does less work.
    order = sorted(range(len(chunks)), key=lambda i: len(chunks[i].text))
    vectors = embedder.passages([chunks[i].text for i in order])
    unsorted = np.empty_like(vectors)
    unsorted[order] = vectors
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".part.npz")
    np.savez(tmp, vectors=unsorted, fingerprint=fingerprint(chunks))
    tmp.replace(path)


def load_vectors(chunks: list[Chunk], path: Path = VECTORS_PATH) -> np.ndarray:
    """Read the vectors; refuse them if the chunks changed since `psr embed`."""
    with np.load(path) as saved:
        if str(saved["fingerprint"]) != fingerprint(chunks):
            raise ValueError("vectors are out of date: run `psr embed` again")
        return saved["vectors"]


class VectorIndex:
    """Exact nearest-neighbour search. 10,000 chunks need no vector database."""

    def __init__(
        self, chunks: list[Chunk], vectors: np.ndarray, embedder: Embedder
    ) -> None:
        self.chunks = chunks
        self.vectors = vectors
        self.embedder = embedder

    def rank(self, query: str) -> list[tuple[int, float]]:
        # Vectors have length 1, so the dot product is the cosine similarity.
        scores = self.vectors @ self.embedder.query(query)
        return [(int(i), float(scores[i])) for i in np.argsort(-scores, kind="stable")]

    def search(
        self, query: str, k: int = 12, max_per_report: int = 3
    ) -> list[tuple[Chunk, float]]:
        return cap_per_report(self.chunks, self.rank(query), k, max_per_report)
