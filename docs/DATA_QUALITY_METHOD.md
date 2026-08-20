# Data Quality Method

Nine criteria, scored **1 (best) to 5 (worst)**, weighted into a single row-level score. Modelled
on the pedigree approach used in LCA data-quality assessment, adapted to Scope 3 accounting.

| Criterion | Weight | Scored on |
|---|---|---|
| method_quality | 0.20 | supplier-specific 1 · activity 2 · spend 4 · unresolved 5 |
| factor_specificity | 0.15 | supplier factor 1 · DEFRA activity 3 · EPA EEIO 4 |
| source_reliability | 0.10 | supplier PCF 1 · supplier portal 2 · ERP 3 · manual entry 4 |
| geographical_relevance | 0.10 | EPA (US factors) on an EU supplier = 4 |
| temporal_relevance | 0.10 | year gap from the reporting year |
| unit_clarity | 0.10 | resolved unit / currency present |
| mapping_confidence_score | 0.10 | from the factor crosswalk |
| completeness | 0.10 | count of missing key fields |
| double_counting_risk | 0.05 | duplicate invoice = 5 |

**Bands:** High ≤ 2.0 · Medium ≤ 3.2 · Low > 3.2

## The geographical penalty is deliberate

EPA factors describe the **US economy**. Applying them to a German steel supplier is a real
weakness, not a rounding detail — that supplier's actual intensity may differ substantially from
the US industry average. The scoring makes that visible rather than burying it.

## Where the score changes behaviour

A quality score nobody acts on is decoration. Here it:

1. **Aggregates by supplier, category, business unit and method** — so weak areas are findable
2. **Drives the engagement-priority matrix** — high emissions + poor data quality is the worst
   quadrant, and those suppliers get contacted first
3. **Feeds the improvement engine**, which ranks by removable uncertainty

## Current result

Average **2.50 / 5** across 936 rows: 169 High, 756 Medium, 11 Low.

## Honest weakness

The criterion weights are a structured judgement by the person who built the model, not an
objective measurement. What the method guarantees is that the judgement is **explicit and
reviewable** — every score is in `data/processed/data_quality_scores.csv`, so a reviewer can
disagree with a specific number rather than with a vague feeling.
