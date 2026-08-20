"""
Primary vs secondary data classification.

CSRD asks companies to disclose how much of the inventory rests on supplier-specific data
versus industry averages. This is the metric that shows whether a footprint is *known* or
merely *estimated*.

  PRIMARY   supplier-reported emissions, or a supplier-specific factor, that passed validation
  SECONDARY spend-based EEIO factors, industry-average activity factors, proxy mappings
"""
from __future__ import annotations
from typing import Any, Dict, List


class PrimarySecondaryEngine:
    def classify(self, row: Dict[str, Any]) -> Dict[str, Any]:
        m = row.get("calculation_method")
        if m == "supplier_specific":
            return {"data_type": "primary",
                    "data_type_reason": "supplier-reported emissions, validated"}
        if row.get("factor_id") == "SUPPLIER-SPECIFIC" and m != "unresolved":
            return {"data_type": "primary",
                    "data_type_reason": "supplier-specific emission factor applied"}
        if m == "activity_based":
            return {"data_type": "secondary",
                    "data_type_reason": "own activity data x industry-average factor"}
        if m == "spend_based":
            conf = row.get("mapping_confidence")
            return {"data_type": "secondary",
                    "data_type_reason": f"spend-based EEIO factor, mapping confidence {conf}"}
        return {"data_type": "unresolved", "data_type_reason": "no method could be applied"}

    def run(self, rows):
        for r in rows:
            r.update(self.classify(r))
        return rows

    def coverage(self, rows: List[Dict[str, Any]]) -> Dict[str, Any]:
        def em(r):
            return r.get("calculated_emissions_kgco2e") or 0.0

        def sp(r):
            return r.get("spend_usd_2022") or 0.0

        tot_em = sum(em(r) for r in rows)
        tot_sp = sum(sp(r) for r in rows)
        prim = [r for r in rows if r.get("data_type") == "primary"]
        sec = [r for r in rows if r.get("data_type") == "secondary"]
        unres = [r for r in rows if r.get("data_type") == "unresolved"]
        sup_prim = {r["supplier_key"] for r in prim}
        sup_all = {r["supplier_key"] for r in rows if r.get("supplier_key")}

        by_cat = {}
        for r in rows:
            c = r.get("mapped_category") or r.get("scope3_category")
            if not c:
                continue
            d = by_cat.setdefault(c, {"total": 0.0, "primary": 0.0})
            d["total"] += em(r)
            if r.get("data_type") == "primary":
                d["primary"] += em(r)
        for c, d in by_cat.items():
            d["primary_pct"] = round(d["primary"] / d["total"] * 100, 1) if d["total"] else 0.0

        return {
            "total_emissions_kgco2e": tot_em,
            "primary_emissions_pct": round(sum(em(r) for r in prim) / tot_em * 100, 1) if tot_em else 0.0,
            "secondary_emissions_pct": round(sum(em(r) for r in sec) / tot_em * 100, 1) if tot_em else 0.0,
            "primary_spend_pct": round(sum(sp(r) for r in prim) / tot_sp * 100, 1) if tot_sp else 0.0,
            "rows_primary": len(prim), "rows_secondary": len(sec), "rows_unresolved": len(unres),
            "suppliers_with_primary": len(sup_prim),
            "suppliers_secondary_only": len(sup_all - sup_prim),
            "primary_by_category": by_cat,
        }
