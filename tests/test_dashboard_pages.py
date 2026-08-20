"""Every dashboard page must EXECUTE, not merely import. One process per page."""
import json, os, subprocess, sys
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNNER = os.path.join(ROOT, "scripts", "run_page_check.py")
PAGES = ["app.py",
         "pages/02_data_cleaning.py", "pages/03_scope3_inventory.py",
         "pages/04_category_explorer.py", "pages/05_supplier_hotspots.py",
         "pages/06_factor_matching.py", "pages/07_primary_secondary.py",
         "pages/08_data_quality_audit.py", "pages/09_double_counting.py",
         "pages/10_uncertainty.py", "pages/11_improvement_priorities.py",
         "pages/12_sources_methodology.py"]


def render(page):
    p = subprocess.run([sys.executable, RUNNER, page], capture_output=True, text=True,
                       timeout=420, cwd=ROOT)
    assert p.returncode == 0, f"{page} raised:\n{p.stderr[-1500:]}"
    return json.loads(p.stdout.strip().splitlines()[-1])


def test_there_are_twelve_pages():
    assert len(PAGES) == 12


@pytest.mark.parametrize("page", PAGES)
def test_page_runs(page):
    out = render(page)
    assert out["metrics"] + out["charts"] + out["dataframes"] + out["markdown"] > 0


def test_home_reports_a_total_and_warnings():
    out = render("app.py")
    assert out["metrics"] >= 9 and out["charts"] >= 3
