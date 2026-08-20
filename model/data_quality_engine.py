"""
Data quality scoring — 9 criteria, 1 (best) to 5 (worst), row level and aggregate.

Modelled on the pedigree approach used in LCA data quality assessment, adapted to Scope 3.
The point is to make weak rows FINDABLE, so an analyst knows which numbers to distrust and
which suppliers to chase first.
"""
from __future__ import annotations
from typing import Any, Dict, List

CRITERIA = ["method_quality", "source_reliability", "factor_specificity",
            "geographical_relevance", "temporal_relevance", "unit_clarity",
            "mapping_confidence_score", "completeness", "double_counting_risk"]

WEIGHTS = {"method_quality": 0.20, "source_reliability": 0.10, "factor_specificity": 0.15,
           "geographical_relevance": 0.10, "temporal_relevance": 0.10, "unit_clarity": 0.10,
           "mapping_confidence_score": 0.10, "completeness": 0.10, "double_counting_risk": 0.05}

METHOD_SCORE = {"supplier_specific": 1, "activity_based": 2, "spend_based": 4, "unresolved": 5}
CONF_SCORE = {"high": 1, "medium": 3, "low": 4, "none": 5}
EU_COUNTRIES = {"DE", "NL", "FR", "PL", "SE", "IE", "AT", "DK", "CZ", "BE", "ES", "IT"}


class DataQualityEngine:
    def score_row(self, row: Dict[str, Any]) -> Dict[str, Any]:
        s = {}
        s["method_quality"] = METHOD_SCORE.get(row.get("calculation_method"), 5)

        src = (row.get("data_source") or "").lower()
        s["source_reliability"] = (1 if "pcf from supplier" in src else
                                   2 if "supplier portal" in src else
                                   3 if "erp" in src or "agency" in src or "contractor" in src else
                                   4 if "manual" in src else 3)

        # EPA factors are 6-digit NAICS industry averages -> not supplier specific
        fid = row.get("factor_id") or ""
        s["factor_specificity"] = (1 if fid == "SUPPLIER-SPECIFIC" else
                                   3 if fid.startswith("DEFRA") else
                                   4 if fid.startswith("EPA") else 5)

        # EPA factors describe the US economy; applying them to EU suppliers is a real weakness
        ctry = row.get("supplier_country") or ""
        if fid == "SUPPLIER-SPECIFIC":
            s["geographical_relevance"] = 1
        elif fid.startswith("EPA"):
            s["geographical_relevance"] = 4 if ctry in EU_COUNTRIES else 3
        elif fid.startswith("DEFRA"):
            s["geographical_relevance"] = 3 if ctry in EU_COUNTRIES else 4
        else:
            s["geographical_relevance"] = 5

        yr = row.get("year") or row.get("price_year")
        try:
            gap = abs(2024 - int(yr))
        except (TypeError, ValueError):
            gap = 5
        s["temporal_relevance"] = 1 if gap <= 1 else 2 if gap <= 2 else 3 if gap <= 4 else 4

        if row.get("calculation_method") == "activity_based":
            s["unit_clarity"] = 1 if row.get("activity_unit") else 4
        elif row.get("calculation_method") == "spend_based":
            s["unit_clarity"] = 2 if row.get("currency") else 3
        else:
            s["unit_clarity"] = 3

        s["mapping_confidence_score"] = CONF_SCORE.get(row.get("mapping_confidence"), 5)

        missing = sum(1 for k in ("spend_amount", "currency", "scope3_category", "supplier_id")
                      if not row.get(k))
        s["completeness"] = min(5, 1 + missing)

        risk = 1
        if row.get("is_duplicate_invoice"):
            risk = 5
        elif "double counting" in (row.get("notes") or "").lower():
            risk = 4
        elif row.get("supplier_reported_emissions_kgco2e") and row.get("activity_value"):
            risk = 3
        s["double_counting_risk"] = risk

        overall = sum(s[k] * WEIGHTS[k] for k in CRITERIA)
        s["overall_data_quality"] = round(overall, 2)
        s["data_quality_band"] = ("High" if overall <= 2.0 else
                                  "Medium" if overall <= 3.2 else "Low")
        return s

    def run(self, rows):
        for r in rows:
            r.update(self.score_row(r))
        return rows

    def aggregate(self, rows: List[Dict[str, Any]], key: str):
        out = {}
        for r in rows:
            k = r.get(key)
            if k is None or k == "":
                continue
            d = out.setdefault(k, {"rows": 0, "sum_dq": 0.0, "emissions": 0.0})
            d["rows"] += 1
            d["sum_dq"] += r.get("overall_data_quality", 5)
            d["emissions"] += r.get("calculated_emissions_kgco2e") or 0.0
        for k, d in out.items():
            d["avg_data_quality"] = round(d["sum_dq"] / d["rows"], 2)
        return out
