# Recruiter pitch

## GitHub repo description (one line)
Turning messy supplier spend data into an auditable Scope 3 inventory — GHG Protocol method
hierarchy, primary/secondary data split, uncertainty and double-counting guardrails. Python +
Streamlit, real EPA/DEFRA factors.

## LinkedIn Featured description
A working Scope 3 carbon-accounting pipeline. It ingests a realistic messy procurement ledger —
inconsistent supplier names, mixed currencies, missing units, duplicate invoices — and produces an
auditable inventory across all 15 GHG Protocol categories, with the primary-vs-secondary data split
CSRD requires, Monte Carlo uncertainty, and 9 double-counting guardrails. Real open emission factors
(US EPA v1.3, UK DEFRA). 12-page dashboard, 82 tests.

## 30-second pitch
> "Scope 3 is usually 70–90% of a company's footprint, and the hard part isn't the maths — it's
> that the data arrives as a procurement export where the same supplier appears five different ways
> and half the units are missing.
>
> I built the pipeline that handles that: cleaning and deduplication, currency and unit
> harmonisation, emission-factor matching against real EPA and DEFRA factors, then the GHG Protocol
> method hierarchy — supplier-specific data first, then activity-based, then spend-based, and
> honestly marking what it can't resolve.
>
> On top of that it produces the primary-versus-secondary split CSRD asks for, uncertainty ranges,
> and 176 double-counting warnings. And an improvement engine that tells a procurement team which
> twenty suppliers to chase first — because 98.7% of the removable uncertainty sits in those twenty."

## CV project title
**Scope 3 Supply-Chain Emissions Engine** — messy procurement data → auditable Scope 3 inventory
(Python, Streamlit, GHG Protocol, EPA/DEFRA factors)
