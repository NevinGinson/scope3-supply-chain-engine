# Scope 3 Supply-Chain Emissions Engine
https://scope3-supply-chain-engine-bttjqqizgpafmqgvpmgsb2.streamlit.app/

**From messy supplier spend data to an auditable Scope 3 inventory** — with a primary/secondary
data split, uncertainty ranges, double-counting guardrails and a full audit trail.

![Scope 3 Engine](linkedin/linkedin_hero.png)

> **Synthetic procurement dataset designed to reproduce realistic Scope 3 data-quality problems,
> processed using real open emission-factor sources** (US EPA v1.3, UK DEFRA/DESNZ).
> Not an official corporate footprint.

## Why Scope 3 data is difficult

Scope 3 usually dominates a company's footprint, but the hard part isn't the arithmetic. It's that
the input is a procurement export where the same supplier appears five different ways, the currency
column is half empty, units switch between `kg`, `t` and `to`, two invoices are booked twice, and
three suppliers sent a real product carbon footprint that has to be handled completely differently
from the other 900 rows.

**Scope 3 accounting is not only calculation. It is data cleaning, factor matching, method
selection and auditability.**

## What the engine does

```
messy ledger → clean → currency/units → factor match → method hierarchy
   → primary/secondary split → double-counting guards → data quality
   → uncertainty → improvement priorities → auditable inventory
```

Covering **all 15 GHG Protocol Scope 3 categories**, with a documented calculation hierarchy:

1. **Supplier-specific** primary data — *if it passes validation*
2. **Activity-based** (quantity × activity factor)
3. **Spend-based** (inflation-adjusted spend × EPA NAICS factor)
4. **Unresolved** — counted and reported, never silently dropped

## Results on the demonstration dataset

| | |
|---|---|
| Transactions processed | **936** |
| Supplier names → real suppliers | **123 → 55** |
| Total inventory | 177,179 t CO₂e |
| Uncertainty (Monte Carlo) | **±46%** (90% CI 143,370 – 224,804 t) |
| Emissions from primary data | **2.1%** (14.5% of spend) |
| Double-counting warnings | **176** across 9 types |
| Unresolved rows | 113 — reported, not hidden |
| Tests / validation checks | **82 / 33** |

![Supplier hotspots](figures/supplier_hotspot_matrix.png)

## Data sources

| Source | Role | Status |
|---|---|---|
| **EPA Supply Chain GHG Emission Factors v1.3** | spend-based factors, NAICS-6, kg CO₂e/2022 USD | real, sample subset |
| **DEFRA/DESNZ GHG Conversion Factors** | activity factors (freight, travel, waste, fuel WTT) | real, sample subset |
| **GHG Protocol Scope 3 Standard** | category definitions, method hierarchy | referenced |
| Supplier ledger | 936 transactions | **synthetic, labelled** |

The spread in the real EPA factors is why category-level matching matters: a euro of **cement**
carries **3.924 kg CO₂e**; a euro of **consulting** carries **0.078** — about 50× apart.

## The synthetic ledger

936 rows, 32 columns, all 15 categories, with deliberate problems: supplier-name variants,
duplicate and missing supplier IDs, four date formats, mixed EUR/USD/GBP, missing currency and
spend, negative credit lines, inconsistent units, activity and spend on the same row,
supplier-reported emissions on 140 rows, 19 duplicate invoices, freight billed twice, and
deliberately mis-coded categories for the validator to catch.

## Two things the engine refuses to do

**It doesn't trust "primary data" blindly.** A supplier-reported figure implying more than
20 kg CO₂e/USD is rejected — EPA's most intensive commodity is cement at 3.92, so anything above
that ceiling is a unit error, not data. The row falls through to the next method and the rejection
goes into the audit trail.

**It doesn't multiply incompatible units.** A `kg CO₂e/tonne.km` factor is never applied to a
dollar amount. If the unit is wrong for the category, the row is marked unresolved rather than
producing a plausible-looking number that is dimensionally meaningless.

## Dashboard

Twelve pages: Home · Data Cleaning · Scope 3 Inventory · Category Explorer · Supplier Hotspots ·
Factor Matching · Primary vs Secondary · Data Quality & Audit Trail · Double-Counting Warnings ·
Uncertainty · Improvement Priorities · Sources & Methodology.

![Primary vs secondary](figures/primary_secondary_split.png)

The **improvement engine** ranks supplier × category groups by *removable uncertainty* rather than
emissions — a large but well-evidenced supplier isn't the priority; a large supplier on a
spend-based proxy is. On this dataset the **top 20 groups hold 98.7% of all removable
uncertainty**, which is the argument for targeted supplier engagement.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py

python scripts/validate_outputs.py   # 33 checks, non-zero exit on failure
pytest -q                            # 82 tests
```

Full instructions, including how to swap in the complete 1,016-commodity EPA file, are in
[`docs/HOW_TO_RUN.md`](docs/HOW_TO_RUN.md).

## Validation

`scripts/validate_outputs.py` enforces rules an auditor would ask about: every calculated row has
a method, a factor source and a calculation note; no emissions without a method; negatives only on
credit lines; all 15 categories present; the unresolved rate disclosed; the point estimate inside
the Monte Carlo CI.

It caught two real defects during development — untraceable currency on 25 rows, and one supplier
ranked three times because `A.G.` tokenised as `a g`. Both are written up in
[`docs/VALIDATION.md`](docs/VALIDATION.md) rather than quietly fixed.

## Limitations

The ledger is synthetic. EPA factors are US EEIO spend-based averages applied to European
suppliers — screening-level only. Spend-based estimates cannot distinguish two suppliers with the
same spend. Not an assured GHG inventory. Full list in
[`docs/LIMITATIONS.md`](docs/LIMITATIONS.md).

## Portfolio relevance

Built to demonstrate the data-engineering half of sustainability work: taking procurement data as
it actually arrives and producing something an auditor could follow.
