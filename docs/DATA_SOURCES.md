# Data Sources

Two kinds of data in this project, and the difference matters:

| Layer | Status |
|---|---|
| Emission factors | **Real open government data** (EPA, DEFRA/DESNZ) |
| Supplier ledger | **Synthetic**, clearly labelled — designed to reproduce realistic data-quality problems |

> Synthetic procurement dataset designed to reproduce realistic Scope 3 data-quality problems,
> processed using real open emission-factor sources.

This is not an official corporate footprint and does not represent any real company's spend.

## 1. EPA Supply Chain GHG Emission Factors v1.3 (primary spend-based anchor)

- **Publisher:** U.S. Environmental Protection Agency
- **File:** `SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv`
- **URL:** https://pasteur.epa.gov/uploads/10.23719/1531143/SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv
- **Coverage:** 1,016 U.S. commodities at NAICS-6
- **Unit:** kg CO₂e per 2022 USD, **purchaser price**
- **GWP:** AR5, 100-year
- **Columns:** SEF without margins, margins (MEF), SEF **with** margins, reference USEEIO code

Built from the USEEIO environmentally-extended input-output model. Free, public, no API key.

**⚠️ This repo ships a documented SAMPLE SUBSET (~88 of 1,016 commodities)** covering the
categories the ledger touches. Every value is a real EPA v1.3 figure, and every row is flagged
`is_sample_subset = yes`.

**To use the full official dataset:** download the CSV above and replace
`data/factors/epa_supply_chain_factors.csv`. The schema is compatible — the pipeline reads
`factor_id`, `naics_code`, `factor_value`, `unit`, `currency_year`.

Real values in the subset, to show the spread:

| NAICS | Commodity | kg CO₂e / 2022 USD |
|---|---|---|
| 327310 | Cement manufacturing | **3.924** |
| 331313 | Primary aluminium | 1.018 |
| 325211 | Plastics resin | 1.045 |
| 331110 | Iron & steel mills | 0.787 |
| 334413 | Semiconductors | 0.215 |
| 541611 | Management consulting | 0.078 |
| 334111 | Electronic computers | **0.058** |

A euro of cement carries ~68× the emissions of a euro of consulting. That spread is the whole
argument for category-level factor matching rather than one blended average.

## 2. DEFRA / DESNZ UK Government GHG Conversion Factors (activity-based + cross-check)

- **Publisher:** UK Department for Energy Security and Net Zero / Defra
- **URL:** https://www.gov.uk/government/collections/government-conversion-factors-for-company-reporting
- **Licence:** Open Government Licence v3.0
- **Used for:** freight (tonne.km), business travel (passenger.km, room.night), waste (tonne),
  fuel & energy WTT (kWh, litre)

Also a documented sample subset (23 factors), same replacement instructions.

## 3. GHG Protocol Corporate Value Chain (Scope 3) Standard

Used for the 15 category definitions, the calculation-method hierarchy, and the
primary-vs-secondary data concept. Not redistributed here — referenced.

## 4. Currency and price-year adjustment

`data/factors/currency_inflation_rates.csv` — ECB/IMF annual average FX rates (EUR, GBP → USD)
and US CPI-based deflators to 2022 USD, because **EPA factors are denominated in 2022 USD**.
Spend booked in 2024 EUR must be converted *and* deflated before the factor is applied. Skipping
that step is one of the most common Scope 3 errors.

## What was deliberately not used

- No blog figures, no vendor marketing numbers, no unsourced "typical" factors.
- No invented emission factors of any kind.
- No claim that the synthetic ledger is real company data.
