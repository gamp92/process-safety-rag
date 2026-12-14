"""Turn report PDFs into page-aware text chunks.

Each chunk remembers its report and page, so every answer can cite
"report X, page N" and a reviewer can open the PDF at that page.
"""

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PyPdfError

from process_safety_rag.catalog import DATA_DIR, Report

CHUNKS_PATH = DATA_DIR / "processed" / "chunks.jsonl"
CHUNK_WORDS = 220
OVERLAP_WORDS = 40
MIN_CHUNK_WORDS = 25  # shorter page fragments are headers/footers, not evidence


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    report_id: str
    title: str
    page: int
    text: str
    source_url: str


def extract_pages(pdf_path: Path) -> list[str]:
    """Return the text of each page (index 0 is page 1).

    A damaged page becomes an empty string with a warning instead of
    stopping the whole ingest: one bad page out of 97 should not cost the
    other 96, or the other reports.
    """
    reader = PdfReader(pdf_path)
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        try:
            pages.append(page.extract_text() or "")
        except PyPdfError as e:
            print(f"  warning: {pdf_path.name} page {number} unreadable, skipped ({e})")
            pages.append("")
    return pages


def split_words(
    text: str, size: int = CHUNK_WORDS, overlap: int = OVERLAP_WORDS
) -> list[str]:
    """Split text into windows of `size` words that overlap by `overlap` words.

    The overlap keeps a sentence that straddles two windows readable in at
    least one of them.
    """
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    words = re.sub(r"\s+", " ", text).strip().split(" ")
    if words == [""]:
        return []
    step = size - overlap
    windows = []
    for start in range(0, len(words), step):
        windows.append(" ".join(words[start : start + size]))
        if start + size >= len(words):
            break
    return windows


def chunk_report(report: Report, pages: list[str]) -> list[Chunk]:
    """Chunk one report page by page, so a chunk never spans two pages."""
    chunks = []
    for page_number, page_text in enumerate(pages, start=1):
        for n, text in enumerate(split_words(page_text)):
            if len(text.split(" ")) < MIN_CHUNK_WORDS:
                continue
            chunks.append(
                Chunk(
                    chunk_id=f"{report.report_id}:p{page_number}:c{n}",
                    report_id=report.report_id,
                    title=f"{report.title} ({report.occurred[:4]})",
                    page=page_number,
                    text=text,
                    source_url=f"{report.pdf_url}#page={page_number}",
                )
            )
    return chunks


def ingest(
    reports: list[Report], out_path: Path = CHUNKS_PATH
) -> tuple[int, list[str]]:
    """Chunk every downloaded report into a JSONL file.

    Returns the chunk count and the ids of reports skipped (PDF missing or
    unreadable), so a partial corpus is visible instead of silent.

    The file is written under a temporary name and only replaces the old one
    at the end: a crash halfway never leaves a half-built index that `brief`
    would use without warning.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_path.with_suffix(".part")
    total = 0
    skipped = []
    with tmp_path.open("w", encoding="utf-8") as f:
        for report in reports:
            if not report.pdf_path.exists():
                skipped.append(report.report_id)
                continue
            try:
                pages = extract_pages(report.pdf_path)
            except (PyPdfError, OSError) as e:
                print(f"{report.report_id}: unreadable PDF, skipped ({e})")
                skipped.append(report.report_id)
                continue
            chunks = chunk_report(report, pages)
            for chunk in chunks:
                f.write(json.dumps(asdict(chunk), ensure_ascii=False) + "\n")
            total += len(chunks)
            print(f"{report.report_id}: {len(chunks)} chunks")
    tmp_path.replace(out_path)
    return total, skipped


def load_chunks(path: Path = CHUNKS_PATH) -> list[Chunk]:
    """Read the chunks written by `ingest`."""
    with path.open(encoding="utf-8") as f:
        return [Chunk(**json.loads(line)) for line in f]
