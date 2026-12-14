"""Baseline retrieval: BM25 keyword search, standard library only.

Deliberately simple. Week 2 measures it with a golden set and compares it
with embeddings; a baseline you can explain beats a fancy one you can't measure.
"""

import math
import re
from collections import Counter

from process_safety_rag.ingest import Chunk

K1 = 1.5  # how fast repeated words stop adding score
B = 0.75  # how much long chunks are penalised

STOPWORDS = frozenset(
    [
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "has",
        "have",
        "in",
        "is",
        "it",
        "its",
        "of",
        "on",
        "or",
        "that",
        "the",
        "this",
        "to",
        "was",
        "were",
        "which",
        "with",
        "will",
        "would",
        "can",
        "could",
        "should",
        "not",
        "no",
    ]
)


def tokenize(text: str) -> list[str]:
    return [
        t
        for t in re.findall(r"[a-z0-9]+", text.lower())
        if t not in STOPWORDS and len(t) > 1
    ]


class BM25Index:
    """In-memory BM25 index over chunks."""

    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        self.doc_tokens = [Counter(tokenize(c.text)) for c in chunks]
        self.doc_lengths = [sum(tf.values()) for tf in self.doc_tokens]
        self.avg_length = sum(self.doc_lengths) / len(chunks) if chunks else 0.0
        doc_freq = Counter(term for tf in self.doc_tokens for term in tf)
        n = len(chunks)
        self.idf = {
            t: math.log(1 + (n - df + 0.5) / (df + 0.5)) for t, df in doc_freq.items()
        }

    def score(self, query_terms: list[str], i: int) -> float:
        tf = self.doc_tokens[i]
        norm = K1 * (1 - B + B * self.doc_lengths[i] / self.avg_length)
        return sum(
            self.idf[t] * tf[t] * (K1 + 1) / (tf[t] + norm)
            for t in query_terms
            if t in tf
        )

    def search(
        self, query: str, k: int = 12, max_per_report: int = 3
    ) -> list[tuple[Chunk, float]]:
        """Top-k chunks for the query, at most `max_per_report` from one report.

        The per-report cap keeps one long report from crowding out the
        other similar incidents a HAZOP team needs to see.
        """
        terms = list(set(tokenize(query)))
        scored = [(self.score(terms, i), i) for i in range(len(self.chunks))]
        scored.sort(reverse=True)
        results: list[tuple[Chunk, float]] = []
        per_report: Counter[str] = Counter()
        for s, i in scored:
            if s <= 0 or len(results) == k:
                break
            chunk = self.chunks[i]
            if per_report[chunk.report_id] >= max_per_report:
                continue
            per_report[chunk.report_id] += 1
            results.append((chunk, s))
        return results
