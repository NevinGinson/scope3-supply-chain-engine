# PROJECT STATUS — Scope 3 Supply-Chain Emissions Engine

| | |
|---|---|
| **Current phase** | **PROJECT COMPLETE — all 7 phases** |
| **Validation** | 24/24 input checks passed |
| **Tests** | 82/82 passing · validation 33/33 |
| **Next** | none — ready to publish (GitHub + LinkedIn) |

## Phase 1 — COMPLETE

### Files created
| File | Rows | Status |
|---|---|---|
| `scripts/prepare_factor_tables.py` | — | ✅ builds all 4 factor tables |
| `scripts/generate_synthetic_supplier_data.py` | — | ✅ builds the messy ledger |
| `scripts/validate_outputs.py` | — | ✅ 24 input-validation checks |
| `data/raw/supplier_transactions_messy.csv` | **936** | ✅ 32 columns, all 15 categories |
| `data/factors/epa_supply_chain_factors.csv` | 89 | ✅ **real EPA v1.3 values**, sample subset |
| `data/factors/defra_activity_factors.csv` | 23 | ✅ **real DEFRA values**, sample subset |
| `data/factors/currency_inflation_rates.csv` | 12 | ✅ EUR/USD/GBP + deflators to 2022 USD |
| `data/factors/factor_crosswalk.csv` | 65 | ✅ keyword → category → factor, with confidence |
| `tests/test_pipeline_outputs.py` | — | ✅ 10 tests |
| `docs/DATA_SOURCES.md` · `METHODOLOGY.md` · `LIMITATIONS.md` | — | ✅ |
| `README.md` · `PROJECT_STATUS.md` · `config.py` · `requirements.txt` · `LICENSE` · `.gitignore` | — | ✅ |

### The mess that was deliberately injected (all verified present)
936 rows containing: 47 missing spend · 56 missing currency · 48 missing category ·
24 negative/credit lines · 19 duplicate invoices · 140 rows with supplier-reported (primary)
emissions · 12 freight-billed-twice traps · 6 outlier-intensity rows · 4 date formats ·
mixed EUR/USD/GBP · inconsistent unit spellings (kg/KG/t/to/tonnes) · supplier-name variants ·
deliberately mis-coded categories.

### Honesty design
- **Factors are real** (EPA v1.3, DEFRA) with source URLs; shipped as documented **sample
  subsets**, every row flagged `is_sample_subset = yes`, with replacement instructions.
- **Ledger is synthetic** and labelled as such in the README, docs, config and validator.
- A test asserts the real EPA cement value (3.924 kg CO₂e/USD) to catch silent factor corruption.

### Unresolved limitations (honest)
- The sandbox blocks direct download from `pasteur.epa.gov`, so the EPA subset was transcribed
  from the real file rather than downloaded at build time. Values are real; coverage is partial.
  Full-file replacement instructions are in `docs/DATA_SOURCES.md`.
- Engines, dashboard, uncertainty and portfolio pack are Phases 2–7.

## Phase 2 — COMPLETE

### Engines built
| File | What it does |
|---|---|
| `model/cleaning_engine.py` | supplier-name normalisation (accents, legal forms, punctuation), dedup, 4 date formats, DE/US number formats, country aliases, duplicate-invoice + credit-note flags |
| `model/currency_engine.py` | EUR/GBP/USD → **USD 2022** (FX × CPI deflator), because EPA factors are 2022-USD denominated |
| `model/unit_engine.py` | 50+ unit spellings → canonical (tonne, tonne.km, passenger.km, kWh, litre, room.night); derives tonne.km from mass × distance |
| `model/factor_matching_engine.py` | 5-step cascade: supplier factor → keyword → category-only → proxy → unresolved; flags category mismatches |
| `scripts/run_pipeline.py` | runs all four stages, writes the clean dataset |

### Executed result (936 rows)
- **123 raw supplier strings → 60 real suppliers**, 46 with merged variants
- 889/936 rows currency-converted; 50 rows had currency assumed **and flagged**
- 164 activity rows unit-resolved; **22 tonne.km derived** from mass × distance
- **100% factor coverage**: 37 supplier-specific, 887 keyword, 12 category-only fallback
- **27 category mismatches caught** — rows coded Cat 1 that the crosswalk says are Cat 2 etc.

### Design decisions
- **No fuzzy-matching library.** Normalisation is deterministic and inspectable — an auditor has
  to be able to see *why* two rows merged, not trust a similarity score.
- **Unresolvable units are not guessed.** A row whose unit cannot be resolved is marked
  unresolved rather than silently calculated.
- **Every assumption is written to the row** (`cleaning_notes`, `currency_note`, `unit_note`,
  `mapping_note`) — this is the audit trail Phase 3 builds on.

### Tests: 34/34 (7 cleaning + 5 currency + 6 unit + 6 matching + 10 Phase-1)

## Phase 3 — COMPLETE

### Engines built
| File | What it does |
|---|---|
| `model/calculation_engine.py` | GHG Protocol method hierarchy: supplier-specific → activity → spend → unresolved, with a plausibility guard on supplier-reported values |
| `model/primary_secondary_engine.py` | CSRD primary-vs-secondary classification + coverage metrics by emissions, spend, supplier and category |
| `model/data_quality_engine.py` | 9 criteria scored 1–5, weighted, banded High/Medium/Low; aggregates by supplier, category, method, BU |
| `model/double_counting_engine.py` | 9 guardrail types with severity and emissions-at-risk |

### Executed result (936 rows)
- **Total: 177,179 t CO₂e** across all 15 categories
- Methods: 134 supplier-specific · 689 secondary · **113 unresolved (reported, not hidden)**
- **Primary data = 2.1% of emissions, 14.5% of spend** — the number CSRD actually asks for
- Data quality avg **2.50/5**: 169 High, 756 Medium, 11 Low
- **176 double-counting warnings**: 49 freight-in-goods-price, 25 category overlap,
  24 mixed-method, 24 negative lines, **19 duplicate invoices**, 17 outlier intensity,
  9 unresolved units, 7 supplier/month repeats, 2 Cat4↔Cat9 confusions

### Two design decisions worth defending
1. **Primary data is not trusted blindly.** A supplier-reported figure implying an absurd
   intensity (> 20 kg CO₂e/USD, when EPA's most intensive commodity is cement at 3.92) is
   **rejected** and the row falls through to the next method, with the rejection written into
   the audit trail. Unit errors dressed up as primary data are a real failure mode.
2. **Dimensional integrity is enforced.** A `kg CO₂e/tonne.km` factor is never multiplied by a
   dollar amount. If the activity unit is wrong for the category and only an activity factor is
   matched, the row is marked **unresolved** rather than producing a plausible-looking number
   that is nonsense.

### A test that was wrong, and the engine that was right
`test_wrong_activity_unit_for_category_falls_through` asserted the engine should fall back to
spend-based. It failed — because falling back would have meant multiplying USD by a tonne.km
factor. The **engine was correct and the test expectation was wrong**; the test now asserts the
correct behaviour and documents why.

### Honest note on the synthetic totals
Waste (Cat 5) dominates at 57% because the synthetic ledger pairs large tonnages with DEFRA's
landfill factor (586 kg CO₂e/tonne). That is an artifact of the **synthetic** data design, not a
claim about any real company's profile. The pipeline behaviour is what is being demonstrated.

## Phase 4 — COMPLETE

### Built
| File | What it does |
|---|---|
| `model/uncertainty_engine.py` | Monte Carlo (lognormal, fixed seed) with relative SD by method: supplier-specific 0.15 · activity 0.30 · spend 0.60 · proxy 0.90 |
| `model/improvement_engine.py` | Ranks supplier × category groups by **uncertainty removable**, not just emissions, with concrete actions |
| `scripts/run_uncertainty.py` | runs both, writes uncertainty_results / drivers / improvement_priority_table |
| `scripts/validate_outputs.py` | **33 checks**, inputs + calculated outputs, non-zero exit on failure |
| `docs/VALIDATION.md` | live harness output + the two defects it caught |

### Executed result
- **177,179 t CO₂e point estimate · 90% CI 143,370 – 224,804 t · ±45.9%**
- Uncertainty by method: activity ±50.5% · spend ±20.4% · supplier-specific ±8.2%
- Improvement engine: 60 groups, **62,609 t of removable uncertainty**, and the
  **top 20 groups hold 98.7% of it** — the whole argument for targeted supplier engagement
- 5 groups have no primary data at all

### Two real defects caught and fixed
1. **Untraceable currency** — 25 spend-based rows exported with a blank currency field while
   carrying a converted USD figure. The assumption was logged but never written back. Fixed with
   `currency_assumed` / `price_year_assumed` flags so the assumption stays visible.
2. **One supplier ranked three times** — "Aluminium Rheintal AG" / "Aluminum Rheintal AG" /
   "Aluminium Rheintal A.G." split into three engagement targets. Causes: `A.G.` tokenised as
   `a g` (never matched the legal-form list) and a genuine EN-GB/EN-US spelling variant. Fixed in
   the cleaning engine + the improvement engine now groups on the canonical key. **60 → 55
   suppliers**; that supplier now correctly consolidates to rank 3.

Both have regression tests. This is the value of running the pipeline rather than reading it.

## Phase 5 — COMPLETE

### Built — all 12 dashboard pages
| Page | Content |
|---|---|
| `app.py` Home | 9 KPI cards, category chart, method mix, DQ bands, uncertainty, top-5 priorities |
| 02 Data Cleaning | before/after, the auditable supplier-merge table, currency/unit/matching stats |
| 03 Scope 3 Inventory | emissions + spend by category, method mix by category, downloadable inventory |
| 04 Category Explorer | per-category suppliers, factors used, transactions, actions |
| 05 Supplier Hotspots | top by emissions/spend, **engagement-priority matrix** (emissions × data quality) |
| 06 Factor Matching | the 5-step cascade, mapping confidence, factor coverage, unresolved rows |
| 07 Primary vs Secondary | the CSRD split by emissions, spend, supplier and category |
| 08 Data Quality & Audit | 9 weighted criteria, aggregates, searchable row-level audit trail |
| 09 Double-Counting | 176 warnings by type and severity, with a plain-English explanation each |
| 10 Uncertainty | Monte Carlo, relative SD by method, CI ranges by category, top drivers |
| 11 Improvement Priorities | ranked by removable uncertainty, with concrete actions |
| 12 Sources & Methodology | calculation hierarchy, real factor tables, 15 categories, all docs |

### Verified, not assumed
- **All 12 pages executed** through Streamlit's `AppTest` (one process per page) — 82/82 tests
- **Server launched and 8 pages screenshotted in a real browser** → `figures/dashboard_*.png`

### Design decisions
- **The pipeline runs once per session** (`@st.cache_resource`) and every page reads the same
  result, so no two pages can disagree.
- **Every table column is a single dtype** (numbers pre-formatted as strings) — mixed-dtype
  columns crash pyarrow's Streamlit rendering.
- **The synthetic-data disclaimer is on every page**, and the inventory page carries an explicit
  note that waste dominance is an artifact of the dataset design, not a real-world finding.

## Phase 6 — COMPLETE

### Built
| Output | Detail |
|---|---|
| `scripts/create_figures.py` → 6 figures | category inventory (by method, log scale), supplier hotspot matrix, primary/secondary split, data quality by category, uncertainty by category, factor-matching coverage |
| `scripts/create_linkedin.py` → 7 assets | hero **1200×628**, featured square **1200×1200**, 5 carousels **exactly 1080×1350** |
| 4 new docs | CALCULATION_METHOD, PRIMARY_SECONDARY_CLASSIFICATION, DATA_QUALITY_METHOD, DOUBLE_COUNTING_GUARDRAILS |
| HOW_TO_RUN | including how to swap in the full 1,016-commodity EPA file |
| README | rewritten: results table, the two things the engine refuses to do, screenshots |
| `portfolio/` | cv_bullets (3 role variants + German), linkedin_post, interview_talking_points (12 Qs), recruiter_pitch, final_upload_checklist |

### Every asset is generated from live pipeline output
The figures and slides run the pipeline at build time, so they cannot drift out of step with the
model. Re-running `create_figures.py` / `create_linkedin.py` regenerates them from current numbers.

### Sizes verified
All LinkedIn assets saved **without** `bbox_inches="tight"` (which silently pads the canvas) and
the exact pixel dimensions are printed on write — 1080×1350 confirmed for all five carousels.

### Tests: 82/82 · validation 33/33

## Phase 7 — COMPLETE  ·  PROJECT COMPLETE

### Final verification
- **Full rebuild from source executed**: factor tables → synthetic ledger → pipeline →
  uncertainty/improvement → figures → LinkedIn assets → validation. Every stage ran clean.
- **Fresh-unpack test**: extracted the final ZIP to an empty directory and ran it there —
  **82/82 tests, 33/33 validation checks**, no setup beyond the archive.
- `scripts/package_project.py` added for dated repackaging.

### Final state
| | |
|---|---|
| Tests | **82** (10 pipeline-output · 7 cleaning · 7 currency · 6 unit · 6 matching · 8 calculation · 6 primary/secondary · 6 data quality · 7 double-counting · 5 supplier grouping · 13 dashboard pages + structure) |
| Validation checks | **33**, non-zero exit on failure |
| Engines | 10 |
| Dashboard pages | 12, all execution-tested |
| Figures | 6 analytical + 9 dashboard screenshots |
| LinkedIn assets | hero, featured square, 5 carousels (exact sizes) |
| Docs | 9 |
| Portfolio files | 5 |

### Headline results
177,179 t CO₂e · ±46% uncertainty (90% CI 143,370–224,804 t) · 2.1% primary data by emissions
(14.5% by spend) · 176 double-counting warnings · 113 unresolved rows disclosed ·
123 supplier spellings → 55 suppliers · all 15 categories.

### Three real defects found by running the code
1. **Untraceable currency** — 25 rows exported with a blank currency field while carrying a
   converted USD figure. Found by the validation harness.
2. **One supplier ranked three times** — `A.G.` tokenised as `a g`; plus an EN-GB/EN-US spelling
   variant. Found by reading the improvement engine's own output.
3. **A wrong test** — `test_wrong_activity_unit_falls_through` expected a spend fallback that would
   have multiplied USD by a tonne.km factor. The engine was right; the test was wrong.

All three are documented in `docs/VALIDATION.md` rather than quietly fixed.

### Remaining (user actions only)
1. Create the GitHub repo and push  2. Verify images render  3. Post the LinkedIn carousel
4. Add a CV bullet  5. Keep `portfolio/interview_talking_points.md` off the public repo
   (already in `.gitignore`)
3: calculation, primary/secondary, data quality,
double-counting · 4: uncertainty, improvement engine, pipeline runner, full validation ·
5: 12-page Streamlit dashboard · 6: figures, LinkedIn, README, portfolio pack · 7: final package.
