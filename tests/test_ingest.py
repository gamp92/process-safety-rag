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


def test_extract_pages_skips_a_damaged_page(monkeypatch, tmp_path):
    from pypdf.errors import PdfStreamError

    from process_safety_rag import ingest as ingest_module

    class Page:
        def __init__(self, text):
            self.text = text

        def extract_text(self):
            if self.text is None:
                raise PdfStreamError("Stream has ended unexpectedly")
            return self.text

    class FakeReader:
        def __init__(self, path):
            self.pages = [Page("first"), Page(None), Page("third")]

    monkeypatch.setattr(ingest_module, "PdfReader", FakeReader)
    assert ingest_module.extract_pages(tmp_path / "x.pdf") == ["first", "", "third"]


def test_ingest_skips_an_unreadable_pdf_and_keeps_going(tmp_path, monkeypatch):
    from pypdf.errors import PdfReadError

    from process_safety_rag import ingest as ingest_module

    monkeypatch.chdir(tmp_path)
    good = Report(
        "good", "Good", "", "2020-01-01", "", "", "", "https://www.csb.gov/g.pdf"
    )
    bad = Report(
        "bad", "Bad", "", "2020-01-01", "", "", "", "https://www.csb.gov/b.pdf"
    )
    for report in (bad, good):
        report.pdf_path.parent.mkdir(parents=True, exist_ok=True)
        report.pdf_path.write_bytes(b"%PDF")

    def fake_extract(path):
        if path.name == "bad.pdf":
            raise PdfReadError("EOF marker not found")
        return [" ".join(["relief valve"] * 50)]

    monkeypatch.setattr(ingest_module, "extract_pages", fake_extract)
    out = tmp_path / "chunks.jsonl"
    total, skipped = ingest([bad, good], out)
    assert skipped == ["bad"]
    assert total > 0 and out.exists()
    assert not out.with_suffix(".part").exists()


def test_ingest_crash_keeps_the_previous_index(tmp_path, monkeypatch):
    from process_safety_rag import ingest as ingest_module

    monkeypatch.chdir(tmp_path)
    REPORT.pdf_path.parent.mkdir(parents=True, exist_ok=True)
    REPORT.pdf_path.write_bytes(b"%PDF")
    out = tmp_path / "chunks.jsonl"
    out.write_text("previous index\n", encoding="utf-8")

    def crash(path):
        raise RuntimeError("unexpected bug")

    monkeypatch.setattr(ingest_module, "extract_pages", crash)
    with pytest.raises(RuntimeError):
        ingest([REPORT], out)
    assert out.read_text(encoding="utf-8") == "previous index\n"
