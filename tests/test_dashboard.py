"""Every dashboard page runs without errors on the processed data."""

from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["overview", "vendors", "products", "inventory"]


@pytest.mark.skipif(not (ROOT / "data/processed/vendor_summary.parquet").exists(), reason="processed data not built")
@pytest.mark.parametrize("page", PAGES)
def test_page_runs(page, monkeypatch):
    monkeypatch.chdir(ROOT / "dashboard")
    monkeypatch.syspath_prepend(str(ROOT / "dashboard"))
    at = AppTest.from_file(str(ROOT / "dashboard" / "views" / f"{page}.py"), default_timeout=60).run()
    assert not at.exception, at.exception
    assert at.title[0].value
