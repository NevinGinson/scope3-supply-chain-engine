"""
Factor matching engine — map each transaction to an emission factor.

Matching cascade, most specific first. Every row records HOW it was matched and with what
confidence, because "which factor did you use and why" is the first question an auditor asks.

  1. supplier-specific factor supplied by the supplier      -> confidence high, PRIMARY
  2. internal_category + keyword hit in the crosswalk       -> confidence from crosswalk
  3. internal_category alone (first crosswalk row)          -> confidence downgraded
  4. Scope 3 category default factor                        -> confidence low (proxy)
  5. no match                                               -> unresolved, reported not hidden

The crosswalk also carries the CATEGORY, so matching and categorisation happen together —
that is what lets the engine catch a row coded Cat 1 that is really Cat 2 capital goods.
"""
from __future__ import annotations
import csv, os
from typing import Any, Dict, List, Optional

class FactorMatchingEngine:
    def __init__(self, factors_dir: str):
        def load(n):
            with open(os.path.join(factors_dir, n), newline="", encoding="utf-8") as f:
                return list(csv.DictReader(f))
        self.epa = {r["factor_id"]: r for r in load("epa_supply_chain_factors.csv")}
        self.defra = {r["factor_id"]: r for r in load("defra_activity_factors.csv")}
        self.crosswalk = load("factor_crosswalk.csv")
        self.factors = {**self.epa, **self.defra}
        # category -> first crosswalk row, used as the proxy fallback
        self.cat_default: Dict[str, Dict] = {}
        for r in self.crosswalk:
            self.cat_default.setdefault(r["scope3_category"], r)
        self.stats = {"supplier_specific": 0, "keyword": 0, "category_only": 0,
                      "proxy_default": 0, "unmatched": 0, "category_corrected": 0}

    def factor_value(self, fid: str) -> Optional[float]:
        r = self.factors.get(fid)
        return float(r["factor_value"]) if r else None

    def factor_meta(self, fid: str) -> Dict[str, Any]:
        r = self.factors.get(fid, {})
        if not r:
            return {}
        is_epa = fid in self.epa
        return {
            "factor_id": fid,
            "factor_value": float(r["factor_value"]),
            "factor_unit": r.get("unit", "kg CO2e/USD"),
            "factor_source": r.get("factor_source", ""),
            "factor_source_url": r.get("source_url", ""),
            "factor_basis": "spend" if is_epa else "activity",
            "factor_currency_year": r.get("currency_year", ""),
            "factor_is_sample_subset": r.get("is_sample_subset", ""),
            "factor_description": r.get("naics_title") or r.get("activity", ""),
        }

    def match(self, row: Dict[str, Any]) -> Dict[str, Any]:
        desc = (row.get("purchase_description") or "").lower()
        icat = (row.get("internal_category") or "").strip()

        # 1. supplier-specific factor
        if row.get("supplier_reported_emission_factor"):
            self.stats["supplier_specific"] += 1
            return {"match_method": "supplier_specific_factor", "mapping_confidence": "high",
                    "factor_id": "SUPPLIER-SPECIFIC",
                    "factor_value": row["supplier_reported_emission_factor"],
                    "factor_unit": row.get("supplier_reported_factor_unit", ""),
                    "factor_source": "Supplier-reported",
                    "factor_source_url": "", "factor_basis": "supplier",
                    "factor_description": "Supplier-provided emission factor",
                    "mapping_note": "Supplier supplied their own factor",
                    "mapped_category": row.get("scope3_category")}

        # 2. internal category + keyword
        best = None
        for cw in self.crosswalk:
            if cw["internal_category"] != icat:
                continue
            for kw in cw["purchase_description_keywords"].split(";"):
                kw = kw.strip().lower()
                if kw and kw in desc:
                    best = cw
                    break
            if best:
                break
        if best:
            self.stats["keyword"] += 1
            conf = best["mapping_confidence"]
            note = f"keyword match in '{best['internal_category']}': {best['mapping_note']}"
        else:
            # 3. internal category alone
            cands = [c for c in self.crosswalk if c["internal_category"] == icat]
            if cands:
                best = cands[0]
                self.stats["category_only"] += 1
                conf = "low" if best["mapping_confidence"] == "high" else "low"
                note = f"category-only fallback to '{icat}' (no keyword hit) - confidence downgraded"
            else:
                # 4. Scope 3 category default proxy
                cat = str(row.get("scope3_category") or "")
                best = self.cat_default.get(cat)
                if best:
                    self.stats["proxy_default"] += 1
                    conf = "low"
                    note = f"PROXY: no category mapping, used default factor for Scope 3 cat {cat}"
                else:
                    self.stats["unmatched"] += 1
                    return {"match_method": "unmatched", "mapping_confidence": "none",
                            "factor_id": "", "factor_value": None, "factor_unit": "",
                            "factor_source": "", "factor_source_url": "", "factor_basis": "",
                            "factor_description": "",
                            "mapping_note": "No factor could be matched - row is UNRESOLVED",
                            "mapped_category": row.get("scope3_category")}

        meta = self.factor_meta(best["factor_id"])
        mapped_cat = int(best["scope3_category"])
        # the crosswalk knows the true category - flag when the ledger disagrees
        if row.get("scope3_category") and row["scope3_category"] != mapped_cat:
            self.stats["category_corrected"] += 1
            note += (f" | CATEGORY MISMATCH: ledger says {row['scope3_category']}, "
                     f"crosswalk says {mapped_cat}")
        return {**meta, "match_method": ("keyword" if self.stats else "keyword"),
                "mapping_confidence": conf, "mapping_note": note,
                "mapped_category": mapped_cat,
                "preferred_method": best["preferred_method"],
                "fallback_method": best["fallback_method"]}

    def run(self, rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        for r in rows:
            r.update(self.match(r))
        return rows
