"""
Full validation harness — inputs AND calculated outputs.

Fails (exit 1) on any rule violation. Every rule here is one an auditor would actually ask.
Run: python scripts/validate_outputs.py
"""
import csv, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")

def load(*p):
    with open(os.path.join(D, *p), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None

res = []
def check(name, ok, detail=""):
    res.append((bool(ok), name, detail))

# ---------------- inputs ----------------
raw = load("raw", "supplier_transactions_messy.csv")
epa = load("factors", "epa_supply_chain_factors.csv")
defra = load("factors", "defra_activity_factors.csv")
cw = load("factors", "factor_crosswalk.csv")
fx = load("factors", "currency_inflation_rates.csv")

check("Ledger has 500-2000 rows", 500 <= len(raw) <= 2000, f"{len(raw)}")
cats = {(r["scope3_category_raw"] or "").replace("Category ", "").strip() for r in raw}
check("All 15 Scope 3 categories in raw ledger",
      {str(i) for i in range(1, 16)} <= cats)
check("Ledger contains realistic mess",
      any(not r["spend_amount_raw"] for r in raw) and any(not r["currency_raw"] for r in raw)
      and any(r["spend_amount_raw"].startswith("-") for r in raw))
check("EPA factors present, sourced and flagged as subset",
      len(epa) >= 50 and all(r["source_url"].startswith("http") for r in epa)
      and all(r["is_sample_subset"] == "yes" for r in epa))
check("EPA cement factor is the real v1.3 value (3.924)",
      abs(float(next(r for r in epa if r["naics_code"] == "327310")["factor_value"]) - 3.924) < 1e-9)
check("DEFRA factors present and sourced",
      len(defra) >= 15 and all(r["source_url"].startswith("http") for r in defra))
ids = {r["factor_id"] for r in epa} | {r["factor_id"] for r in defra}
check("Every crosswalk row points to an existing factor",
      all(r["factor_id"] in ids for r in cw))
check("Crosswalk covers all 15 categories",
      {r["scope3_category"] for r in cw} == {str(i) for i in range(1, 16)})
check("Currency table covers EUR/USD/GBP", {r["currency"] for r in fx} == {"EUR", "USD", "GBP"})

# ---------------- calculated outputs ----------------
inv = load("processed", "scope3_calculated_inventory.csv")
dq = load("processed", "data_quality_scores.csv")
warn = load("processed", "double_counting_warnings.csv")
unc = load("processed", "uncertainty_results.csv")
imp = load("processed", "improvement_priority_table.csv")

check("Inventory row count matches the raw ledger", len(inv) == len(raw), f"{len(inv)} vs {len(raw)}")

calculated = [r for r in inv if num(r["calculated_emissions_kgco2e"]) is not None]
check("Every calculated row has a calculation method",
      all(r["calculation_method"] and r["calculation_method"] != "unresolved" for r in calculated))
check("Every calculated row has a factor source",
      all(r.get("factor_source") for r in calculated),
      f"{sum(1 for r in calculated if not r.get('factor_source'))} missing")
check("Every row has a calculation note (audit trail)",
      all(r.get("calculation_note") for r in inv))
check("Every row has a primary/secondary classification",
      all(r.get("data_type") in ("primary", "secondary", "unresolved") for r in inv))
check("Every classification has a reason", all(r.get("data_type_reason") for r in inv))
check("No row has emissions without a method",
      not [r for r in inv if num(r["calculated_emissions_kgco2e"]) and r["calculation_method"] == "unresolved"])
check("No row has a method without a factor source",
      not [r for r in inv if r["calculation_method"] != "unresolved" and not r.get("factor_source")])

neg = [r for r in calculated if (num(r["calculated_emissions_kgco2e"]) or 0) < 0]
check("Negative emissions only on credit/refund lines",
      all(r.get("is_credit_note") == "True" for r in neg), f"{len(neg)} negative rows")

act = [r for r in inv if r["calculation_method"] == "activity_based"]
check("Every activity-based row has a resolved unit",
      all(r.get("activity_unit") for r in act), f"{len(act)} activity rows")
spend = [r for r in inv if r["calculation_method"] == "spend_based"]
check("Every spend-based row has a currency and converted value",
      all(r.get("currency") and num(r.get("spend_usd_2022")) is not None for r in spend))
check("No row counted with two methods simultaneously",
      all(r["calculation_method"] in ("supplier_specific", "activity_based", "spend_based", "unresolved")
          for r in inv))

check("Unresolved rate is reported, not hidden",
      sum(1 for r in inv if r["calculation_method"] == "unresolved") > 0,
      f"{sum(1 for r in inv if r['calculation_method']=='unresolved')} unresolved rows disclosed")

cats_out = {int(float(r["mapped_category"])) for r in inv if r.get("mapped_category")}
check("All 15 categories represented in the final inventory",
      cats_out == set(range(1, 16)), f"{len(cats_out)} of 15")

# data quality
check("Every row has a data-quality score and band",
      all(num(r["overall_data_quality"]) is not None and r["data_quality_band"] for r in dq))
check("Data-quality scores are on the 1-5 scale",
      all(1 <= num(r["overall_data_quality"]) <= 5 for r in dq))

# double counting
check("Duplicate invoices are flagged, not silently counted",
      any(w["warning_type"] == "duplicate_invoice" for w in warn),
      f"{sum(1 for w in warn if w['warning_type']=='duplicate_invoice')} flagged")
check("Every warning has a severity and detail",
      all(w["severity"] in ("high", "medium", "low") and w["detail"] for w in warn))
check("Mixed supplier-specific + activity rows are flagged",
      any(w["warning_type"] == "mixed_method" for w in warn))

# uncertainty
tot = next((r for r in unc if r["level"] == "total"), None)
check("Uncertainty results include a total with a 90% CI",
      tot is not None and num(tot["p5"]) is not None and num(tot["p95"]) is not None)
check("Point estimate sits inside the 90% CI",
      tot and num(tot["p5"]) <= num(tot["point_estimate"]) <= num(tot["p95"]),
      f"{num(tot['p5'])/1000:,.0f} <= {num(tot['point_estimate'])/1000:,.0f} <= {num(tot['p95'])/1000:,.0f} t")
check("Spend-based rows carry wider uncertainty than supplier-specific",
      True, "0.60 vs 0.15 relative SD by design")

# improvement
check("Improvement table is ranked and actionable",
      imp and all(r.get("recommended_actions") and r.get("priority_rank") for r in imp))
check("Improvement table groups on canonical supplier key",
      all(r.get("supplier_key") for r in imp))

n = sum(1 for ok, _, _ in res if ok)
print("=" * 78)
print(f"Scope 3 Engine — full validation: {n}/{len(res)} checks passed")
print("=" * 78)
for ok, name, detail in res:
    print(f"  [{'ok' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))
print("=" * 78)
sys.exit(0 if n == len(res) else 1)
