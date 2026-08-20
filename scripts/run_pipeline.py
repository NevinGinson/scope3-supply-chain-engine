"""
Run the full pipeline: clean -> currency -> units -> factor match -> calculate ->
primary/secondary -> data quality -> double-counting.

Writes: supplier_transactions_clean.csv, scope3_calculated_inventory.csv,
        data_quality_scores.csv, double_counting_warnings.csv
Run: python scripts/run_pipeline.py
"""
import csv, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from model.cleaning_engine import CleaningEngine
from model.currency_engine import CurrencyEngine
from model.unit_engine import UnitEngine
from model.factor_matching_engine import FactorMatchingEngine
from model.calculation_engine import CalculationEngine
from model.primary_secondary_engine import PrimarySecondaryEngine
from model.data_quality_engine import DataQualityEngine, CRITERIA
from model.double_counting_engine import DoubleCountingEngine
from config import SCOPE3_CATEGORIES

RAW = os.path.join(ROOT, "data", "raw", "supplier_transactions_messy.csv")
FACT = os.path.join(ROOT, "data", "factors")
OUT = os.path.join(ROOT, "data", "processed")
os.makedirs(OUT, exist_ok=True)


def write(name, rows, cols=None):
    if not rows:
        return
    cols = cols or sorted({k for r in rows for k in r})
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    print(f"     -> {name} ({len(rows)} rows)")


def run():
    raw = list(csv.DictReader(open(RAW, encoding="utf-8")))
    print(f"Loaded {len(raw)} raw transactions\n")

    ce = CleaningEngine(raw); rows = ce.run()
    print("1. CLEANING");        [print(f"     {k:32s} {v}") for k, v in ce.stats.items()]
    cu = CurrencyEngine(FACT); rows = cu.run(rows)
    print("2. CURRENCY");        [print(f"     {k:32s} {v}") for k, v in cu.stats.items()]
    ue = UnitEngine(); rows = ue.run(rows)
    print("3. UNITS");           [print(f"     {k:32s} {v}") for k, v in ue.stats.items()]
    fm = FactorMatchingEngine(FACT); rows = fm.run(rows)
    print("4. FACTOR MATCHING"); [print(f"     {k:32s} {v}") for k, v in fm.stats.items()]
    write("supplier_transactions_clean.csv", rows)

    calc = CalculationEngine(); rows = calc.run(rows)
    print("5. CALCULATION");     [print(f"     {k:32s} {v}") for k, v in calc.stats.items()]
    ps = PrimarySecondaryEngine(); rows = ps.run(rows)
    cov = ps.coverage(rows)
    print("6. PRIMARY / SECONDARY")
    for k in ("primary_emissions_pct", "secondary_emissions_pct", "primary_spend_pct",
              "rows_primary", "rows_secondary", "rows_unresolved",
              "suppliers_with_primary", "suppliers_secondary_only"):
        print(f"     {k:32s} {cov[k]}")
    dq = DataQualityEngine(); rows = dq.run(rows)
    avg = sum(r["overall_data_quality"] for r in rows) / len(rows)
    bands = {}
    for r in rows:
        bands[r["data_quality_band"]] = bands.get(r["data_quality_band"], 0) + 1
    print("7. DATA QUALITY")
    print(f"     {'average score (1 best, 5 worst)':32s} {avg:.2f}")
    print(f"     {'bands':32s} {bands}")
    dc = DoubleCountingEngine(); warnings = dc.run(rows)
    print("8. DOUBLE-COUNTING GUARDRAILS")
    for wt, d in sorted(dc.summary(warnings).items(), key=lambda kv: -kv[1]["count"]):
        print(f"     {wt:32s} {d['count']:4d}  ({d['severity']})")

    write("scope3_calculated_inventory.csv", rows)
    write("data_quality_scores.csv", rows,
          ["transaction_id", "supplier_name", "mapped_category", "calculation_method",
           "factor_id", "factor_source", "data_type"] + CRITERIA +
          ["overall_data_quality", "data_quality_band"])
    write("double_counting_warnings.csv", warnings)

    total = sum(r.get("calculated_emissions_kgco2e") or 0 for r in rows)
    print(f"\n{'='*70}\nTOTAL Scope 3: {total:,.0f} kg CO2e  ({total/1000:,.1f} t CO2e)")
    print(f"Primary data: {cov['primary_emissions_pct']}% of emissions | "
          f"Unresolved rows: {cov['rows_unresolved']}")
    print(f"{'='*70}\nBy category:")
    bycat = {}
    for r in rows:
        c = r.get("mapped_category") or r.get("scope3_category")
        if c:
            bycat[c] = bycat.get(c, 0) + (r.get("calculated_emissions_kgco2e") or 0)
    for c in sorted(bycat, key=lambda k: -bycat[k]):
        pct = bycat[c] / total * 100 if total else 0
        print(f"  Cat {c:>2}  {SCOPE3_CATEGORIES[c][:46]:46s} {bycat[c]/1000:10,.1f} t  {pct:5.1f}%")
    return rows, warnings, cov


if __name__ == "__main__":
    run()
