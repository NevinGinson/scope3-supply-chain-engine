# Validation

Two layers, both executed. `scripts/validate_outputs.py` returns a non-zero exit code on any
violation, so it fails a build rather than printing a warning nobody reads.

## Rules enforced

**Inputs** — ledger size and mess, all 15 categories present, EPA/DEFRA factors sourced and
flagged as subsets, the real EPA cement value (3.924) intact, crosswalk integrity, currency
coverage.

**Calculated outputs** — every calculated row has a method, a factor source and a calculation
note; every row has a primary/secondary classification with a reason; no emissions without a
method; no method without a source; negatives only on credit lines; activity rows have resolved
units; spend rows have a currency and a converted value; no row counted with two methods; all 15
categories in the final inventory; the unresolved rate is disclosed, not hidden; data-quality
scores in range; duplicate invoices flagged; every warning has severity and detail; the point
estimate sits inside the Monte Carlo 90% CI; the improvement table is ranked and actionable.

## Live output

```
==============================================================================
Scope 3 Engine — full validation: 33/33 checks passed
==============================================================================
  [ok] Ledger has 500-2000 rows  (936)
  [ok] All 15 Scope 3 categories in raw ledger
  [ok] Ledger contains realistic mess
  [ok] EPA factors present, sourced and flagged as subset
  [ok] EPA cement factor is the real v1.3 value (3.924)
  [ok] DEFRA factors present and sourced
  [ok] Every crosswalk row points to an existing factor
  [ok] Crosswalk covers all 15 categories
  [ok] Currency table covers EUR/USD/GBP
  [ok] Inventory row count matches the raw ledger  (936 vs 936)
  [ok] Every calculated row has a calculation method
  [ok] Every calculated row has a factor source  (0 missing)
  [ok] Every row has a calculation note (audit trail)
  [ok] Every row has a primary/secondary classification
  [ok] Every classification has a reason
  [ok] No row has emissions without a method
  [ok] No row has a method without a factor source
  [ok] Negative emissions only on credit/refund lines  (12 negative rows)
  [ok] Every activity-based row has a resolved unit  (162 activity rows)
  [ok] Every spend-based row has a currency and converted value
  [ok] No row counted with two methods simultaneously
  [ok] Unresolved rate is reported, not hidden  (113 unresolved rows disclosed)
  [ok] All 15 categories represented in the final inventory  (15 of 15)
  [ok] Every row has a data-quality score and band
  [ok] Data-quality scores are on the 1-5 scale
  [ok] Duplicate invoices are flagged, not silently counted  (19 flagged)
  [ok] Every warning has a severity and detail
  [ok] Mixed supplier-specific + activity rows are flagged
  [ok] Uncertainty results include a total with a 90% CI
  [ok] Point estimate sits inside the 90% CI  (143,370 <= 177,179 <= 224,804 t)
  [ok] Spend-based rows carry wider uncertainty than supplier-specific  (0.60 vs 0.15 relative SD by design)
  [ok] Improvement table is ranked and actionable
  [ok] Improvement table groups on canonical supplier key
==============================================================================
```

## Two defects the validator caught

**1. Untraceable currency (found by the harness).** 25 spend-based rows exported with a blank
`currency` field while carrying a converted USD figure. The currency engine had correctly assumed
EUR and logged the assumption in `cleaning_notes`, but never wrote the assumed value back to the
row. An auditor reading the CSV would have seen a USD number with no stated source currency. Fixed:
the assumed currency and price year are now written back, with `currency_assumed` /
`price_year_assumed` flags so the assumption stays visible rather than becoming invisible fact.

**2. One supplier appearing three times (found by the improvement engine's own output).**
"Aluminium Rheintal AG", "Aluminum Rheintal AG" and "Aluminium Rheintal A.G." ranked as three
separate engagement targets. Two real causes: `A.G.` was tokenised as `a g` and never matched the
legal-form list, and Aluminium/Aluminum is a genuine EN-GB/EN-US variant in supplier master data.
Fixed in the cleaning engine (abbreviation collapsing before punctuation splitting, plus a
spelling-variant map applied to the canonical key only), and the improvement engine now groups on
the canonical key rather than the display name. Result: 60 → 55 suppliers, and that supplier
correctly consolidates to one entry at rank 3.

Both have regression tests (`tests/test_supplier_grouping.py`, `tests/test_currency_engine.py`).

## Test suite

`pytest -q` → **68 tests**: cleaning 7 · currency 7 · units 6 · factor matching 6 ·
calculation 8 · primary/secondary 6 · data quality 6 · double counting 7 · supplier grouping 5 ·
pipeline outputs 10.

### A test that was wrong and the engine that was right
`test_wrong_activity_unit_for_category_falls_through` asserted a fall-back to spend-based when the
activity unit is invalid. It failed — because falling back would have multiplied a USD amount by a
`kg CO₂e/tonne.km` factor, which is dimensionally meaningless. The engine correctly marked the row
unresolved. The test now asserts the correct behaviour and documents why.
