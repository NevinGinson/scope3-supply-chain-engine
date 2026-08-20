"""
Improvement-priority engine — what should the team fix first?

Ranks supplier x category groups by how much uncertainty could be REMOVED, not simply by
emissions. A huge but well-evidenced supplier is not the priority; a large supplier sitting on
a spend-based proxy is. Priority score = absolute uncertainty removable by moving that group to
supplier-specific data.
"""
from __future__ import annotations
from typing import Any, Dict, List

from model.uncertainty_engine import UncertaintyEngine, BANDS

TARGET_RSD = BANDS["supplier_specific"]

ACTIONS = {
    "spend_based": "Request supplier-specific PCF (currently spend-based industry average)",
    "activity_based": "Request supplier-specific emission factor to replace industry average",
    "unresolved": "Fix the source data - missing spend/unit/category means no method applies",
    "supplier_specific": "Validate the supplier's methodology; already primary data",
}


class ImprovementEngine:
    def __init__(self):
        self.unc = UncertaintyEngine()

    def run(self, rows: List[Dict[str, Any]], warnings: List[Dict] = None) -> List[Dict]:
        warn_by_txn: Dict[str, List[str]] = {}
        for w in (warnings or []):
            warn_by_txn.setdefault(w["transaction_id"], []).append(w["warning_type"])

        groups: Dict[tuple, Dict[str, Any]] = {}
        for r in rows:
            # group on the CANONICAL supplier key, not the display name - display names still
            # vary ("Aluminium Rheintal AG" vs "Aluminum Rheintal AG") and grouping on them
            # splits one supplier into several rows in the engagement list
            key = (r.get("supplier_key") or r.get("supplier_name") or "(unknown)",
                   r.get("mapped_category") or r.get("scope3_category"))
            g = groups.setdefault(key, {
                "supplier_key": key[0],
                "supplier_name": r.get("supplier_name") or key[0],
                "scope3_category": key[1], "n_rows": 0,
                "emissions_kgco2e": 0.0, "spend_usd_2022": 0.0, "sum_dq": 0.0,
                "methods": set(), "has_primary": False, "abs_uncertainty": 0.0,
                "warnings": set()})
            em = r.get("calculated_emissions_kgco2e") or 0.0
            g["n_rows"] += 1
            g["emissions_kgco2e"] += em
            g["spend_usd_2022"] += r.get("spend_usd_2022") or 0.0
            g["sum_dq"] += r.get("overall_data_quality", 5)
            g["methods"].add(r.get("calculation_method"))
            if r.get("data_type") == "primary":
                g["has_primary"] = True
            g["abs_uncertainty"] += em * self.unc.rsd_for(r)
            for wt in warn_by_txn.get(r.get("transaction_id"), []):
                g["warnings"].add(wt)

        out = []
        for g in groups.values():
            if not g["emissions_kgco2e"]:
                continue
            avg_dq = g["sum_dq"] / g["n_rows"]
            achievable = g["emissions_kgco2e"] * TARGET_RSD
            removable = max(0.0, g["abs_uncertainty"] - achievable)
            method = ("unresolved" if "unresolved" in g["methods"] and len(g["methods"]) == 1
                      else "spend_based" if "spend_based" in g["methods"]
                      else "activity_based" if "activity_based" in g["methods"]
                      else "supplier_specific")
            intensity = (g["emissions_kgco2e"] / g["spend_usd_2022"]
                         if g["spend_usd_2022"] > 0 else None)
            actions = [ACTIONS[method]]
            if "duplicate_invoice" in g["warnings"]:
                actions.append("Verify duplicate invoice before counting")
            if "freight_in_goods_price" in g["warnings"]:
                actions.append("Split freight from purchased goods to avoid double counting")
            if "category_overlap" in g["warnings"] or "cat4_cat9_confusion" in g["warnings"]:
                actions.append("Correct the Scope 3 category mapping")
            if "inconsistent_unit" in g["warnings"]:
                actions.append("Confirm unit and quantity with the supplier")
            out.append({
                "supplier_key": g["supplier_key"],
                "supplier_name": g["supplier_name"], "scope3_category": g["scope3_category"],
                "n_rows": g["n_rows"],
                "emissions_kgco2e": round(g["emissions_kgco2e"], 1),
                "spend_usd_2022": round(g["spend_usd_2022"], 2),
                "emissions_intensity_kgco2e_per_usd": round(intensity, 3) if intensity else None,
                "avg_data_quality": round(avg_dq, 2),
                "has_primary_data": g["has_primary"],
                "dominant_method": method,
                "current_uncertainty_kgco2e": round(g["abs_uncertainty"], 1),
                "uncertainty_removable_kgco2e": round(removable, 1),
                "priority_score": round(removable, 1),
                "warnings": ";".join(sorted(g["warnings"])),
                "recommended_actions": " | ".join(actions),
            })
        out.sort(key=lambda d: -d["priority_score"])
        for i, d in enumerate(out, 1):
            d["priority_rank"] = i
        return out

    def summary(self, table: List[Dict], top_n: int = 20) -> Dict[str, Any]:
        tot_unc = sum(d["current_uncertainty_kgco2e"] for d in table)
        top = table[:top_n]
        return {
            "groups": len(table),
            "total_uncertainty_kgco2e": round(tot_unc, 1),
            "removable_total_kgco2e": round(sum(d["uncertainty_removable_kgco2e"] for d in table), 1),
            "top20_share_of_removable_pct": round(
                sum(d["uncertainty_removable_kgco2e"] for d in top)
                / sum(d["uncertainty_removable_kgco2e"] for d in table) * 100, 1) if table else 0.0,
            "groups_without_primary": sum(1 for d in table if not d["has_primary_data"]),
        }
