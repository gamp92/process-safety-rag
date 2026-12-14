from pathlib import Path

from process_safety_rag.catalog import Report
from process_safety_rag.download import download_report

REPORT = Report("acme", "Acme", "", "", "", "", "", "https://invalid.example/acme.pdf")


def test_existing_file_is_skipped_without_network(tmp_path: Path):
    dest = tmp_path / "acme.pdf"
    dest.write_bytes(b"%PDF-1.7 already here")
    assert download_report(REPORT, dest) is False
