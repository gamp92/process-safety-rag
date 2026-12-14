"""Catalog of CSB investigation reports: the manifest that drives the pipeline.

The manifest (`data/reports.csv`) is small, committed metadata: one row per
report with its public PDF URL. The PDFs themselves live in `data/raw/` and are
never committed.
"""

import csv
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path("data")
MANIFEST = DATA_DIR / "reports.csv"
RAW_DIR = DATA_DIR / "raw"
CSB_BASE_URL = "https://www.csb.gov"


@dataclass(frozen=True)
class Report:
    """One CSB investigation and its final report."""

    report_id: str
    title: str
    location: str
    occurred: str
    released: str
    accident_type: str
    page_url: str
    pdf_url: str

    @property
    def pdf_path(self) -> Path:
        return RAW_DIR / f"{self.report_id}.pdf"


def load_catalog(path: Path = MANIFEST) -> list[Report]:
    """Read the manifest CSV into a list of reports, in file order."""
    with path.open(newline="", encoding="utf-8") as f:
        return [Report(**row) for row in csv.DictReader(f)]
