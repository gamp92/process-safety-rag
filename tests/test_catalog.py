from pathlib import Path

from process_safety_rag.catalog import MANIFEST, load_catalog

HEADER = "report_id,title,location,occurred,released,accident_type,page_url,pdf_url\n"


def test_load_catalog_reads_rows(tmp_path: Path):
    csv_path = tmp_path / "reports.csv"
    csv_path.write_text(
        HEADER + 'acme,Acme Fire,"Houston, TX",01/02/2020,03/04/2022,Fire,'
        "https://www.csb.gov/acme/,https://www.csb.gov/assets/acme.pdf\n",
        encoding="utf-8",
    )
    [report] = load_catalog(csv_path)
    assert report.location == "Houston, TX"
    assert report.pdf_path.name == "acme.pdf"


def test_committed_manifest_is_valid():
    reports = load_catalog(MANIFEST)
    ids = [r.report_id for r in reports]
    assert len(ids) == len(set(ids)), "report ids must be unique"
    assert all(r.pdf_url.startswith("https://www.csb.gov/") for r in reports)
