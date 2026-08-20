"""Phase 1 tests: the ledger and factor tables must be present, messy, and traceable."""
import csv, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")

def load(*p):
    with open(os.path.join(D, *p), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def test_ledger_size():
    raw = load("raw", "supplier_transactions_messy.csv")
    assert 500 <= len(raw) <= 2000

def test_all_fifteen_categories_present():
    raw = load("raw", "supplier_transactions_messy.csv")
    cats = {(r["scope3_category_raw"] or "").replace("Category ", "").strip() for r in raw}
    assert {str(i) for i in range(1, 16)} <= cats

def test_ledger_is_actually_messy():
    raw = load("raw", "supplier_transactions_messy.csv")
    assert any(not r["spend_amount_raw"] for r in raw)
    assert any(not r["currency_raw"] for r in raw)
    assert any(r["spend_amount_raw"].startswith("-") for r in raw)
    assert len(raw) > len({r["invoice_id"] for r in raw})

def test_supplier_name_variants_exist():
    raw = load("raw", "supplier_transactions_messy.csv")
    names = {r["supplier_raw"] for r in raw}
    assert any(n.isupper() for n in names)
    assert len(names) > 60

def test_epa_factors_real_and_labelled():
    epa = load("factors", "epa_supply_chain_factors.csv")
    assert len(epa) >= 50
    assert all(r["is_sample_subset"] == "yes" for r in epa)
    assert all(r["source_url"].startswith("http") for r in epa)
    cement = next(r for r in epa if r["naics_code"] == "327310")
    assert abs(float(cement["factor_value"]) - 3.924) < 1e-9   # real EPA v1.3 value

def test_defra_factors_present():
    d = load("factors", "defra_activity_factors.csv")
    assert len(d) >= 15
    assert all(float(r["factor_value"]) > 0 for r in d)

def test_crosswalk_points_to_real_factors():
    epa = load("factors", "epa_supply_chain_factors.csv")
    defra = load("factors", "defra_activity_factors.csv")
    cw = load("factors", "factor_crosswalk.csv")
    ids = {r["factor_id"] for r in epa} | {r["factor_id"] for r in defra}
    assert all(r["factor_id"] in ids for r in cw)

def test_crosswalk_covers_all_categories():
    cw = load("factors", "factor_crosswalk.csv")
    assert {r["scope3_category"] for r in cw} == {str(i) for i in range(1, 16)}

def test_currency_table_has_three_currencies():
    fx = load("factors", "currency_inflation_rates.csv")
    assert {r["currency"] for r in fx} == {"EUR", "USD", "GBP"}

def test_validation_harness_passes():
    p = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "validate_outputs.py")],
                       capture_output=True, text=True, timeout=120, cwd=ROOT)
    assert p.returncode == 0, p.stdout[-2000:]
