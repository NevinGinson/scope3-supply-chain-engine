# Methodology

## The problem this solves

Scope 3 typically dominates a company's footprint, and the hard part is not the arithmetic —
it's that the input data arrives as a procurement export: inconsistent supplier names, mixed
currencies, missing units, duplicated invoices, and a handful of suppliers who sent a real
product carbon footprint that has to be treated differently from everything else.

This engine is the pipeline between that export and an auditable inventory.

## Pipeline

```
messy supplier ledger (936 rows)
        │
        ▼  cleaning engine        supplier names, dedup, dates, missing values
        ▼  currency engine        EUR/GBP/USD → USD, price-year → 2022 USD
        ▼  unit engine            kg/t/to/tonnes → tonne; km/KM → km; etc.
        ▼  factor matching        keyword crosswalk → EPA NAICS / DEFRA activity factor
        ▼  calculation engine     method hierarchy (below)
        ▼  primary/secondary      classification + coverage metrics
        ▼  double-counting guards warnings table
        ▼  data-quality scoring   9 criteria, 1-5, row-level and aggregate
        ▼  uncertainty            method-based ranges + Monte Carlo
        ▼  improvement engine     what to fix first
        │
        ▼  auditable Scope 3 inventory + audit trail
```

## Calculation-method hierarchy

Applied per row, highest available wins:

| Priority | Method | Condition | Formula |
|---|---|---|---|
| 1 | Supplier-specific | supplier reported emissions present and pass validation | reported value |
| 2 | Activity-based | physical quantity + unit + matching activity factor | quantity × factor |
| 3 | Spend-based | spend + currency + category mapping | (spend → 2022 USD) × EPA factor |
| 4 | Unresolved | none of the above | none — counted and reported, not hidden |

Unresolved rows are a **reported output**, not a silent drop. A pipeline that quietly discards
rows it can't handle is worse than one that admits the gap.

## Spend-based calculation, in full

```
spend_usd_2022 = spend_raw × fx_rate(currency, year) × us_deflator(price_year → 2022)
emissions_kgco2e = spend_usd_2022 × epa_factor(naics)
```

The EPA factor is quoted at **purchaser price with margins**, so it is applied to the invoiced
amount, not an ex-works price.

## Primary vs secondary

CSRD requires disclosure of how much of the inventory rests on supplier-specific data versus
industry averages. Classification:

- **Primary** — supplier-reported emissions, or a supplier-specific emission factor, where the
  value passes validation
- **Secondary** — spend-based EEIO factors, industry-average activity factors, proxy mappings,
  estimated quantities

## Scope 3 category coverage

All 15 GHG Protocol categories are represented in the ledger and in the crosswalk, including the
ones people usually skip (10 processing, 13 downstream leased, 14 franchises, 15 investments).

## Honesty design

- The ledger is synthetic and labelled as such everywhere.
- The emission factors are real and cited to the file and URL.
- The shipped factor tables are sample subsets, flagged row-by-row, with replacement instructions.
- Nothing claims to be an assured corporate GHG inventory.
