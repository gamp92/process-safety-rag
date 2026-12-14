from pathlib import Path

import pytest

from process_safety_rag.catalog import Report
from process_safety_rag.download import download_report

REPORT = Report("acme", "Acme", "", "", "", "", "", "https://invalid.example/acme.pdf")


def test_existing_file_is_skipped_without_network(tmp_path: Path):
    dest = tmp_path / "acme.pdf"
    dest.write_bytes(b"%PDF-1.7 already here")
    assert download_report(REPORT, dest) is False


def test_url_outside_csb_is_refused_before_any_request(tmp_path: Path):
    with pytest.raises(ValueError, match="outside"):
        download_report(REPORT, tmp_path / "new.pdf")
