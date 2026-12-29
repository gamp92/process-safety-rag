"""Retrieval: BM25 keyword search, and its fusion with other rankings.

BM25 is the baseline, standard library only. `HybridIndex` merges it with
semantic search (embed.py). `psr eval` measures each one on the golden set.
"""

import math
import re
from collections import Counter
from pathlib import Path
from typing import Protocol

from process_safety_rag.catalog import DATA_DIR
from process_safety_rag.ingest import Chunk

SYNONYMS_PATH = DATA_DIR / "synonyms.csv"

K1 = 1.5  # how fast repeated words stop adding score
B = 0.75  # how much long chunks are penalised
RRF_K = 60  # standard value from the RRF paper; not tuned on our golden set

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


def cap_per_report(
    chunks: list[Chunk], ranking: list[tuple[int, float]], k: int, max_per_report: int
) -> list[tuple[Chunk, float]]:
    """First k chunks of a ranking, at most `max_per_report` from one report.

    The per-report cap keeps one long report from crowding out the
    other similar incidents a HAZOP team needs to see.
    """
    results: list[tuple[Chunk, float]] = []
    per_report: Counter[str] = Counter()
    for i, score in ranking:
        if len(results) == k:
            break
        chunk = chunks[i]
        if per_report[chunk.report_id] >= max_per_report:
            continue
        per_report[chunk.report_id] += 1
        results.append((chunk, score))
    return results


class Ranker(Protocol):
    chunks: list[Chunk]

    def rank(self, query: str) -> list[tuple[int, float]]: ...


class Synonyms:
    """Groups of equivalent terms ("PSV", "relief valve"...) from a versioned file.

    Each group gets one extra token (e.g. `syn0`). Every time a text mentions
    any term of the group, that token is added once, to chunks and queries
    alike, so "PSV" in a question matches "pressure relief valve" in a report.
    The original words stay, so exact matches still score as before.
    """

    def __init__(self, groups: list[list[str]]) -> None:
        self.patterns = []
        for n, terms in enumerate(groups):
            # Longest first, so "pressure relief valve" is not also counted as "relief valve".
            # An optional "s"/"es" lets "heat exchangers" match "heat exchanger".
            alternatives = "|".join(
                re.escape(t.lower()) for t in sorted(terms, key=len, reverse=True)
            )
            self.patterns.append(
                (
                    re.compile(rf"(?<![a-z0-9])(?:{alternatives})(?:e?s)?(?![a-z0-9])"),
                    f"syn{n}",
                )
            )

    @classmethod
    def load(cls, path: Path = SYNONYMS_PATH) -> "Synonyms":
        groups = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                groups.append([t.strip() for t in line.split(";") if t.strip()])
        return cls(groups)

    def expand(self, tokens: list[str], text: str) -> list[str]:
        lowered = text.lower()
        extra = [
            token for pattern, token in self.patterns for _ in pattern.finditer(lowered)
        ]
        return tokens + extra


class BM25Index:
    """In-memory BM25 index over chunks, optionally with synonym groups."""

    def __init__(self, chunks: list[Chunk], synonyms: Synonyms | None = None) -> None:
        self.chunks = chunks
        self.synonyms = synonyms
        self.doc_tokens = [Counter(self._tokens(c.text)) for c in chunks]
        self.doc_lengths = [sum(tf.values()) for tf in self.doc_tokens]
        self.avg_length = sum(self.doc_lengths) / len(chunks) if chunks else 0.0
        doc_freq = Counter(term for tf in self.doc_tokens for term in tf)
        n = len(chunks)
        self.idf = {
            t: math.log(1 + (n - df + 0.5) / (df + 0.5)) for t, df in doc_freq.items()
        }

    def _tokens(self, text: str) -> list[str]:
        tokens = tokenize(text)
        return self.synonyms.expand(tokens, text) if self.synonyms else tokens

    def score(self, query_terms: list[str], i: int) -> float:
        tf = self.doc_tokens[i]
        norm = K1 * (1 - B + B * self.doc_lengths[i] / self.avg_length)
        return sum(
            self.idf[t] * tf[t] * (K1 + 1) / (tf[t] + norm)
            for t in query_terms
            if t in tf
        )

    def rank(self, query: str) -> list[tuple[int, float]]:
        """Every chunk that shares a word with the query, best first."""
        # Sorted, so float sums (and ties) do not depend on set order.
        terms = sorted(set(self._tokens(query)))
        scored = [(self.score(terms, i), i) for i in range(len(self.chunks))]
        scored.sort(reverse=True)
        return [(i, s) for s, i in scored if s > 0]

    def search(
        self, query: str, k: int = 12, max_per_report: int = 3
    ) -> list[tuple[Chunk, float]]:
        return cap_per_report(self.chunks, self.rank(query), k, max_per_report)


class HybridIndex:
    """Reciprocal rank fusion (RRF) of several rankings over the same chunks.

    BM25 scores and cosine similarities are on different scales, so RRF ignores
    them and adds 1 / (60 + position): a chunk near the top of both lists wins.
    """

    def __init__(self, rankers: list[Ranker], depth: int = 100) -> None:
        self.rankers = rankers
        self.chunks = rankers[0].chunks
        self.depth = depth  # chunks taken from each ranking before merging

    def search(
        self, query: str, k: int = 12, max_per_report: int = 3
    ) -> list[tuple[Chunk, float]]:
        fused: dict[int, float] = {}
        for ranker in self.rankers:
            top = ranker.rank(query)[: self.depth]
            for position, (i, _) in enumerate(top, start=1):
                fused[i] = fused.get(i, 0.0) + 1 / (RRF_K + position)
        ranking = sorted(fused.items(), key=lambda item: (-item[1], item[0]))
        return cap_per_report(self.chunks, ranking, k, max_per_report)
