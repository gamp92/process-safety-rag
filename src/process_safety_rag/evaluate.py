"""Retrieval evals: does search bring back the right report, page and cause?

A golden set is a list of unit or change descriptions, each labelled by hand
with the CSB reports a HAZOP team should see and the pages that matter.
Three scores, measured separately because each one fails differently:

- report hit: an expected report is in the top k.
- page hit: a retrieved chunk is on a labelled page of that report.
  The right report on the wrong page counts as a miss.
- cause hit: a retrieved chunk is on a page that explains the cause,
  not one that only names the equipment.

Hits say whether the answer is in the top k; cause MRR (mean reciprocal rank)
says how high: 1 / position of the first cause page, 0 if there is none.

Each question also says how it was written: `seen` (with the report open),
`blind` (from memory, the way a new engineer would phrase it) or `agent`
(by an AI agent that saw only the equipment name). Keyword search should do
worse on blind ones; splitting the score shows by how much.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from process_safety_rag.ingest import Chunk

GOLDEN_PATH = Path("evals") / "golden.jsonl"
WRITTEN_AS = ("seen", "blind", "agent")


@dataclass(frozen=True)
class Expected:
    """One report a question should retrieve, with its labelled pages."""

    report_id: str
    pages: frozenset[int]  # pages relevant to the scenario
    cause_pages: frozenset[int]  # subset of pages that explain the cause


@dataclass(frozen=True)
class Question:
    qid: str
    written: str  # one of WRITTEN_AS
    description: str
    expected: tuple[Expected, ...]


@dataclass(frozen=True)
class Result:
    question: Question
    report_hit: bool
    page_hit: bool
    cause_hit: bool
    cause_reciprocal_rank: float  # 1 / position of the first cause page, else 0
    retrieved: tuple[tuple[str, int], ...]  # (report_id, page) in rank order


class Retriever(Protocol):
    def search(self, query: str, k: int = 12) -> list[tuple[Chunk, float]]: ...


def load_golden(path: Path = GOLDEN_PATH) -> list[Question]:
    """Read and validate the golden set; fail loudly on a bad label."""
    questions = []
    with path.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            if not line.strip():
                continue
            row = json.loads(line)
            if row["written"] not in WRITTEN_AS:
                raise ValueError(f"line {line_no}: written must be one of {WRITTEN_AS}")
            expected = []
            for e in row["expected"]:
                pages = frozenset(e["pages"])
                cause_pages = frozenset(e["cause_pages"])
                if not cause_pages <= pages:
                    raise ValueError(
                        f"line {line_no}: cause_pages must be a subset of pages"
                    )
                expected.append(Expected(e["report_id"], pages, cause_pages))
            if not expected:
                raise ValueError(f"line {line_no}: no expected reports")
            questions.append(
                Question(row["id"], row["written"], row["description"], tuple(expected))
            )
    return questions


def score_question(question: Question, retriever: Retriever, k: int = 12) -> Result:
    retrieved = tuple(
        (chunk.report_id, chunk.page)
        for chunk, _ in retriever.search(question.description, k=k)
    )
    by_report = {e.report_id: e for e in question.expected}
    hits = [(by_report[r], page) for r, page in retrieved if r in by_report]
    causes = {(e.report_id, page) for e in question.expected for page in e.cause_pages}
    first_cause = next(
        (rank for rank, hit in enumerate(retrieved, start=1) if hit in causes), None
    )
    return Result(
        question=question,
        report_hit=bool(hits),
        page_hit=any(page in e.pages for e, page in hits),
        cause_hit=first_cause is not None,
        cause_reciprocal_rank=1 / first_cause if first_cause else 0.0,
        retrieved=retrieved,
    )


def evaluate(
    questions: list[Question], retriever: Retriever, k: int = 12
) -> list[Result]:
    return [score_question(q, retriever, k) for q in questions]


def summarize(results: list[Result]) -> dict[str, dict[str, float]]:
    """Scores per group: all questions, then one group per way of writing."""
    groups = {"all": results}
    for written in WRITTEN_AS:
        groups[written] = [r for r in results if r.question.written == written]
    summary = {}
    for name, rows in groups.items():
        n = len(rows)
        summary[name] = {
            "n": n,
            "report_hit": sum(r.report_hit for r in rows) / n if n else 0.0,
            "page_hit": sum(r.page_hit for r in rows) / n if n else 0.0,
            "cause_hit": sum(r.cause_hit for r in rows) / n if n else 0.0,
            "cause_mrr": sum(r.cause_reciprocal_rank for r in rows) / n if n else 0.0,
        }
    return summary


def to_markdown(results: list[Result], k: int, retriever: str = "bm25") -> str:
    """A report a person can read: the scores, then every miss."""
    summary = summarize(results)
    lines = [
        f"# Retrieval eval: {retriever} (top {k})",
        "",
        "| Group | n | Report hit | Page hit | Cause hit | Cause MRR |",
        "|---|---|---|---|---|---|",
    ]
    for name, s in summary.items():
        if not s["n"]:
            continue
        lines.append(
            f"| {name} | {s['n']} | {s['report_hit']:.0%} | {s['page_hit']:.0%} "
            f"| {s['cause_hit']:.0%} | {s['cause_mrr']:.2f} |"
        )
    lines += [
        "",
        "## Per question",
        "",
        f"Yes/no compares all {k} retrieved pages with the labels, not only the top 3.",
        "Cause rank is the position of the first cause page.",
        "",
        (
            "| id | question | written | report | page | cause | cause rank "
            "| expected cause pages (labels) | top 3 retrieved |"
        ),
        "|---|---|---|---|---|---|---|---|---|",
    ]
    mark = {True: "yes", False: "**no**"}
    for r in results:
        top = ", ".join(f"{rid} p{page}" for rid, page in r.retrieved[:3]) or "nothing"
        labels = "; ".join(
            f"{e.report_id} {', '.join(map(str, sorted(e.cause_pages)))}"
            for e in r.question.expected
        )
        rank = round(1 / r.cause_reciprocal_rank) if r.cause_hit else "-"
        lines.append(
            f"| {r.question.qid} | {r.question.description} "
            f"| {r.question.written} | {mark[r.report_hit]} "
            f"| {mark[r.page_hit]} | {mark[r.cause_hit]} | {rank} "
            f"| {labels} | {top} |"
        )
    return "\n".join(lines) + "\n"
