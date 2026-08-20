# Primary vs Secondary Data Classification

## Why it matters

CSRD requires undertakings to disclose how much of the Scope 3 inventory rests on
supplier-specific (primary) data versus industry averages (secondary). It is the metric that
separates a footprint that is **known** from one that is **estimated**.

## Classification rules

| Class | Applies when |
|---|---|
| **Primary** | supplier-reported emissions that passed validation, or a supplier-specific emission factor was applied |
| **Secondary** | spend-based EEIO factor, industry-average activity factor, proxy mapping, or estimated quantity |
| **Unresolved** | no method could be applied |

Note the deliberate choice: **activity-based is secondary.** Own activity data multiplied by an
industry-average factor is better evidence than spend, but the *factor* is still an average. Only
supplier-specific data counts as primary.

## Outputs produced

- % of **emissions** from primary data
- % of **spend** covered by primary data
- supplier count with primary data vs secondary-only
- primary coverage **per Scope 3 category**
- row-level `data_type` and `data_type_reason`

## Current result on this dataset

Primary data covers **2.1% of emissions and 14.5% of spend**, with 26 suppliers providing some
primary data. That low figure is not a pipeline failure — it reflects how much supplier-specific
data actually exists in the synthetic ledger, which is realistic. Most companies starting Scope 3
are in exactly this position.

## The improvement path

The improvement engine ranks supplier × category groups by **removable uncertainty**, so the
question "which suppliers should we ask for a PCF first?" has a quantitative answer rather than
a political one. On this dataset the top 20 groups hold **98.7%** of all removable uncertainty.
