"""Download the report PDFs listed in the manifest.

Polite by design: one request at a time, a pause between downloads, a clear
User-Agent, and files already on disk are skipped, so re-running is cheap.
"""

import time
import urllib.parse
import urllib.request
from pathlib import Path

from process_safety_rag.catalog import Report

USER_AGENT = "process-safety-rag/0.1 (open-source research project)"
PAUSE_SECONDS = 1.0
TIMEOUT_SECONDS = 60
ALLOWED_HOST = "www.csb.gov"
MAX_BYTES = 200 * 1024 * 1024  # the largest CSB report we use is ~30 MB


def download_report(report: Report, dest: Path | None = None) -> bool:
    """Download one report PDF. Returns True if a new file was written."""
    dest = dest or report.pdf_path
    if dest.exists() and dest.stat().st_size > 0:
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    if urllib.parse.urlsplit(report.pdf_url).hostname != ALLOWED_HOST:
        raise ValueError(f"{report.report_id}: refusing a URL outside {ALLOWED_HOST}")
    request = urllib.request.Request(report.pdf_url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        # urlopen follows redirects: check where we ended up, not only where we asked.
        if urllib.parse.urlsplit(response.geturl()).hostname != ALLOWED_HOST:
            raise ValueError(f"{report.report_id}: redirected outside {ALLOWED_HOST}")
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f"{report.report_id}: larger than {MAX_BYTES} bytes")
    if not data.startswith(b"%PDF"):
        raise ValueError(
            f"{report.report_id}: response is not a PDF ({report.pdf_url})"
        )
    # Write to a temp name first so an interrupted run never leaves a half PDF.
    tmp = dest.with_suffix(".part")
    tmp.write_bytes(data)
    tmp.replace(dest)
    return True


def download_all(reports: list[Report]) -> list[str]:
    """Download every report; returns the ids that failed (and keeps going)."""
    failed = []
    for i, report in enumerate(reports, start=1):
        try:
            if download_report(report):
                print(f"[{i}/{len(reports)}] downloaded {report.report_id}")
                time.sleep(PAUSE_SECONDS)
            else:
                print(f"[{i}/{len(reports)}] already have {report.report_id}")
        except (OSError, ValueError) as e:
            print(f"[{i}/{len(reports)}] FAILED {report.report_id}: {e}")
            failed.append(report.report_id)
    return failed
