# CV bullets — Scope 3 Supply-Chain Emissions Engine

## 1. Sustainability / ESG Data Analyst

**Scope 3 Supply-Chain Emissions Engine** *(Python, Streamlit, GHG Protocol, EPA/DEFRA factors)*
- Built an end-to-end Scope 3 accounting pipeline processing 936 supplier transactions across all
  15 GHG Protocol categories: supplier-name deduplication (123 spellings → 55 suppliers), currency
  and price-year harmonisation to 2022 USD, unit standardisation and emission-factor matching
- Implemented the GHG Protocol method hierarchy with a primary/secondary data split, 9-criterion
  data-quality scoring, Monte Carlo uncertainty (±46%) and 9 double-counting guardrails that
  raised 176 warnings; 82 automated tests and 33 validation checks

## 2. Scope 3 / Carbon Accounting Analyst

**Scope 3 Supply-Chain Emissions Engine** *(Python, GHG Protocol, EPA v1.3, DEFRA)*
- Implemented the full GHG Protocol calculation hierarchy — supplier-specific → activity-based →
  spend-based → unresolved — using **real open emission factors** (US EPA Supply Chain GHG Factors
  v1.3 at NAICS-6, UK DEFRA/DESNZ conversion factors), with correct FX conversion and CPI
  deflation to the factors' 2022 USD base year
- Built validation that rejects implausible supplier-reported values (>20 kg CO₂e/USD, against
  EPA's most intensive commodity at 3.92) and enforces dimensional integrity, plus double-counting
  guardrails covering duplicate invoices, Cat 1/2 and Cat 4/9 overlap, and freight billed twice
- Produced the CSRD primary-vs-secondary disclosure split and an improvement engine ranking
  suppliers by **removable uncertainty**, showing 98.7% of it concentrated in 20 groups

## 3. Procurement Sustainability Working Student

**Scope 3 Supply-Chain Emissions Engine** *(Python, Streamlit)*
- Turned a messy procurement export — inconsistent supplier names, mixed currencies, missing
  units, duplicate invoices — into an auditable emissions inventory with a 12-page dashboard
- Built a supplier engagement-priority matrix (emissions × data quality) and an action list telling
  a procurement team **which suppliers to ask for product carbon footprints first**
- Documented every assumption and limitation; the validation harness caught two real defects that
  are written up rather than hidden

## German (Lebenslauf format)

**Scope-3-Lieferketten-Emissionsmodell** *(Python, Streamlit, GHG Protocol, EPA/DEFRA)*
- Vollständige Scope-3-Bilanzierungs-Pipeline für 936 Lieferantentransaktionen über alle 15
  GHG-Protocol-Kategorien: Datenbereinigung, Währungs- und Einheitenharmonisierung,
  Emissionsfaktor-Zuordnung mit realen offenen Faktoren (US EPA v1.3, DEFRA)
- Berechnungshierarchie, Primär-/Sekundärdaten-Split (CSRD), Datenqualitätsbewertung,
  Monte-Carlo-Unsicherheit (±46 %) und 9 Doppelzählungs-Prüfungen; 82 automatisierte Tests

## The line that gets asked about

> "The validator caught a bug where one supplier was ranked three separate times — `A.G.` was
> being tokenised as `a g`, so it never matched the legal-form list. That's the kind of thing you
> only find by running the pipeline, not by reading the code."
