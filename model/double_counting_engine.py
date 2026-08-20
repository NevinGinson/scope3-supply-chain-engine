"""
Double-counting guardrails.

The failure mode that quietly inflates Scope 3 inventories. The engine cannot resolve these
automatically - it flags them with enough context for a human to decide, which is the correct
division of labour.
"""
from __future__ import annotations
from collections import defaultdict
from typing import Any, Dict, List

SEVERITY = {"duplicate_invoice": "high", "mixed_method": "high",
            "freight_in_goods_price": "medium", "category_overlap": "medium",
            "cat4_cat9_confusion": "medium", "cat3_scope12_overlap": "medium",
            "negative_line": "low", "inconsistent_unit": "low", "outlier_intensity": "high",
            "supplier_month_category_repeat": "medium"}


class DoubleCountingEngine:
    def run(self, rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        warnings = []

        def add(row, wtype, detail):
            warnings.append({
                "transaction_id": row.get("transaction_id"), "invoice_id": row.get("invoice_id"),
                "supplier_name": row.get("supplier_name"),
                "scope3_category": row.get("mapped_category") or row.get("scope3_category"),
                "warning_type": wtype, "severity": SEVERITY.get(wtype, "medium"),
                "emissions_at_risk_kgco2e": row.get("calculated_emissions_kgco2e"),
                "detail": detail})

        # 1. duplicate invoices
        by_inv = defaultdict(list)
        for r in rows:
            if r.get("invoice_id"):
                by_inv[r["invoice_id"]].append(r)
        for inv, group in by_inv.items():
            if len(group) > 1:
                for r in group[1:]:
                    add(r, "duplicate_invoice",
                        f"Invoice {inv} appears {len(group)}x (first: {group[0]['transaction_id']}). "
                        f"Counting both double-counts these emissions.")

        # 2. same supplier + category + month booked repeatedly
        by_scm = defaultdict(list)
        for r in rows:
            if r.get("supplier_key") and r.get("date"):
                by_scm[(r["supplier_key"], r.get("mapped_category"), r["date"][:7])].append(r)
        for (sup, cat, month), group in by_scm.items():
            if len(group) >= 4:
                add(group[0], "supplier_month_category_repeat",
                    f"{len(group)} lines for the same supplier/category/month ({month}). "
                    f"Check these are distinct purchases, not a re-booking.")

        # 3. supplier-reported emissions AND activity/spend data present
        for r in rows:
            if (r.get("supplier_reported_emissions_kgco2e") is not None
                    and r.get("activity_value") is not None):
                add(r, "mixed_method",
                    "Supplier-reported emissions AND activity data both present. Only one method "
                    f"may be counted; engine used '{r.get('calculation_method')}'.")

        # 4. freight already inside the goods price
        for r in rows:
            note = (r.get("notes") or "").lower()
            if "freight" in note and ("included" in note or "double counting" in note):
                add(r, "freight_in_goods_price",
                    "Freight may already be inside the supplier's goods price AND invoiced "
                    "separately here (Cat 1 vs Cat 4 overlap).")

        # 5. category mismatch between ledger and crosswalk (Cat1/Cat2, Cat4/Cat9)
        for r in rows:
            led, mapped = r.get("scope3_category"), r.get("mapped_category")
            if led and mapped and led != mapped:
                wtype = ("cat4_cat9_confusion" if {led, mapped} == {4, 9}
                         else "category_overlap")
                add(r, wtype,
                    f"Ledger coded Cat {led}, crosswalk says Cat {mapped}. "
                    f"Miscategorisation risks counting the same activity in two categories.")

        # 6. Cat 3 overlap with Scope 1/2
        for r in rows:
            if (r.get("mapped_category") == 3
                    and "wtt" not in (r.get("purchase_description") or "").lower()
                    and "loss" not in (r.get("purchase_description") or "").lower()):
                add(r, "cat3_scope12_overlap",
                    "Cat 3 must cover ONLY upstream (WTT / T&D losses). If this is the energy "
                    "itself it belongs in Scope 1 or 2, not Scope 3.")

        # 7. negative / credit lines
        for r in rows:
            if r.get("is_credit_note"):
                add(r, "negative_line",
                    "Negative spend (credit/refund). Confirm the original line is also in scope, "
                    "otherwise the credit understates the inventory.")

        # 8. unit present but unresolvable
        for r in rows:
            if r.get("quantity") is not None and not r.get("activity_unit"):
                add(r, "inconsistent_unit",
                    f"Quantity present but unit '{r.get('unit_raw')}' not recognised - "
                    f"activity method unavailable, fell back to spend.")

        # 9. outlier intensity
        vals = [(r, (r.get("calculated_emissions_kgco2e") or 0) / r["spend_usd_2022"])
                for r in rows if r.get("spend_usd_2022") and r["spend_usd_2022"] > 0
                and r.get("calculated_emissions_kgco2e")]
        if vals:
            ints = sorted(v for _, v in vals)
            p95 = ints[int(len(ints) * 0.95)]
            for r, v in vals:
                if v > max(p95 * 3, 10):
                    add(r, "outlier_intensity",
                        f"Intensity {v:,.1f} kg CO2e/USD is far above the 95th percentile "
                        f"({p95:,.2f}). Likely a unit error or misreported supplier value.")
        return warnings

    def summary(self, warnings):
        out = defaultdict(lambda: {"count": 0, "emissions_at_risk": 0.0, "severity": ""})
        for w in warnings:
            d = out[w["warning_type"]]
            d["count"] += 1
            d["emissions_at_risk"] += w["emissions_at_risk_kgco2e"] or 0.0
            d["severity"] = w["severity"]
        return dict(out)
