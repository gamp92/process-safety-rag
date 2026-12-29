import json

import pytest

from process_safety_rag.evaluate import (
    Expected,
    Question,
    evaluate,
    load_golden,
    summarize,
    to_markdown,
)
from process_safety_rag.ingest import Chunk


class FakeRetriever:
    """Returns a fixed ranking, so the scoring logic is tested alone."""

    def __init__(self, hits: list[tuple[str, int]]) -> None:
        self.hits = hits

    def search(self, query: str, k: int = 12) -> list[tuple[Chunk, float]]:
        chunks = [Chunk(f"{r}:p{p}:c0", r, r, p, "text", "u") for r, p in self.hits]
        return [(c, 1.0) for c in chunks[:k]]


def question(written: str = "seen") -> Question:
    return Question(
        "q1",
        written,
        "raffinate splitter startup",
        (Expected("bp-texas-city", frozenset({20, 21}), frozenset({21})),),
    )


def test_right_report_and_cause_page_scores_all_three():
    [r] = evaluate([question()], FakeRetriever([("other", 1), ("bp-texas-city", 21)]))
    assert (r.report_hit, r.page_hit, r.cause_hit) == (True, True, True)


def test_right_report_wrong_page_is_a_page_miss():
    [r] = evaluate([question()], FakeRetriever([("bp-texas-city", 99)]))
    assert (r.report_hit, r.page_hit, r.cause_hit) == (True, False, False)


def test_relevant_page_that_does_not_explain_cause():
    [r] = evaluate([question()], FakeRetriever([("bp-texas-city", 20)]))
    assert (r.report_hit, r.page_hit, r.cause_hit) == (True, True, False)


def test_hits_beyond_k_do_not_count():
    hits = [("other", n) for n in range(12)] + [("bp-texas-city", 21)]
    [r] = evaluate([question()], FakeRetriever(hits), k=12)
    assert not r.report_hit


def test_cause_rank_uses_the_first_cause_page_and_is_zero_on_a_miss():
    hits = [("other", 21), ("bp-texas-city", 20), ("bp-texas-city", 21)]
    [found] = evaluate([question()], FakeRetriever(hits))
    [missed] = evaluate([question()], FakeRetriever(hits[:2]))
    assert found.cause_reciprocal_rank == pytest.approx(1 / 3)
    assert missed.cause_reciprocal_rank == 0.0
    assert summarize([found, missed])["all"]["cause_mrr"] == pytest.approx(1 / 6)


def test_summary_splits_seen_and_blind():
    results = evaluate(
        [question("seen"), question("blind")], FakeRetriever([("bp-texas-city", 21)])
    ) + evaluate([question("blind")], FakeRetriever([]))
    s = summarize(results)
    assert s["all"]["n"] == 3
    assert s["seen"]["report_hit"] == 1.0
    assert s["blind"]["report_hit"] == 0.5
    report = to_markdown(results, 12)
    assert "**no**" in report
    assert "raffinate splitter startup" in report
    assert "| 1 | bp-texas-city 21 | bp-texas-city p21 |" in report


def write_golden(tmp_path, row: dict):
    path = tmp_path / "golden.jsonl"
    path.write_text(json.dumps(row) + "\n", encoding="utf-8")
    return path


ROW = {
    "id": "q1",
    "written": "blind",
    "description": "x",
    "expected": [{"report_id": "a", "pages": [1, 2], "cause_pages": [2]}],
}


def test_load_golden_reads_a_valid_row(tmp_path):
    [q] = load_golden(write_golden(tmp_path, ROW))
    assert q.written == "blind"
    assert q.expected[0].cause_pages == frozenset({2})


def test_load_golden_rejects_cause_page_outside_pages(tmp_path):
    bad = {**ROW, "expected": [{"report_id": "a", "pages": [1], "cause_pages": [5]}]}
    with pytest.raises(ValueError, match="subset"):
        load_golden(write_golden(tmp_path, bad))


def test_load_golden_rejects_unknown_written(tmp_path):
    with pytest.raises(ValueError, match="written"):
        load_golden(write_golden(tmp_path, {**ROW, "written": "guess"}))
