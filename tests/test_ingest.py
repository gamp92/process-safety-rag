import pytest

from process_safety_rag.catalog import Report
from process_safety_rag.ingest import chunk_report, ingest, split_words

REPORT = Report(
    "acme", "Acme Fire", "", "2019-04-02", "", "", "", "https://www.csb.gov/a.pdf"
)


def test_split_words_overlaps_windows():
    words = " ".join(f"w{i}" for i in range(10))
    windows = split_words(words, size=4, overlap=1)
    assert windows[0] == "w0 w1 w2 w3"
    assert windows[1].startswith("w3")  # one word of overlap
    assert windows[-1].endswith("w9")


def test_split_words_rejects_overlap_not_smaller_than_size():
    with pytest.raises(ValueError):
        split_words("a b c", size=2, overlap=2)


def test_chunks_keep_page_numbers_and_drop_fragments():
    long_page = " ".join(["relief valve"] * 50)
    chunks = chunk_report(REPORT, ["Page header only", long_page])
    assert chunks, "the long page must produce chunks"
    assert all(c.page == 2 for c in chunks)
    assert chunks[0].source_url.endswith("#page=2")
    assert chunks[0].chunk_id == "acme:p2:c0"
    assert (
        chunks[0].title == "Acme Fire (2019)"
    )  # the year tells the reader how old the lesson is


def test_ingest_reports_missing_pdfs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # REPORT.pdf_path is relative, so nothing exists here
    total, missing = ingest([REPORT], tmp_path / "chunks.jsonl")
    assert (total, missing) == (0, ["acme"])
