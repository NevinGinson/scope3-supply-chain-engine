"""
Calculation engine — apply the GHG Protocol method hierarchy, one row at a time.

  1 supplier_specific : supplier reported emissions, IF they pass validation
  2 activity_based    : activity quantity x activity factor (unit must match)
  3 spend_based       : spend in USD2022 x EPA NAICS factor
  4 unresolved        : none of the above -> reported, never silently dropped

Supplier-reported values are NOT trusted blindly. A reported number that implies an absurd
intensity against the invoice is rejected and the row falls through to the next method, with
the rejection written into the audit trail. "Primary data" is only better when it is credible.
"""
from __future__ import annotations
from typing import Any, Dict, List

# a supplier-reported figure implying more than this many kg CO2e per USD of spend is
# rejected as implausible. EPA's most intensive commodity (cement) is 3.92 kg/USD, so 20
# is a deliberately generous ceiling that still catches unit errors and typos.
MAX_PLAUSIBLE_INTENSITY = 20.0
MIN_PLAUSIBLE_INTENSITY = 0.0001

ACTIVITY_UNIT_OK = {
    3: {"kWh", "litre"}, 4: {"tonne.km"}, 5: {"tonne"}, 6: {"passenger.km", "room.night"},
    7: {"passenger.km"}, 9: {"tonne.km"}, 11: {"kWh"}, 12: {"tonne"},
}


class CalculationEngine:
    def __init__(self):
        self.stats = {"supplier_specific": 0, "activity_based": 0, "spend_based": 0,
                      "unresolved": 0, "supplier_value_rejected": 0}

    def validate_supplier_value(self, row) -> tuple:
        """Returns (ok, reason). Guards against unit errors dressed up as primary data."""
        v = row.get("supplier_reported_emissions_kgco2e")
        if v is None:
            return False, "no supplier-reported value"
        if v < 0:
            return False, "supplier-reported value is negative"
        spend = row.get("spend_usd_2022")
        if spend and spend > 0:
            intensity = v / spend
            if intensity > MAX_PLAUSIBLE_INTENSITY:
                return False, (f"REJECTED: implies {intensity:,.1f} kg CO2e/USD, above the "
                               f"{MAX_PLAUSIBLE_INTENSITY} plausibility ceiling "
                               f"(EPA's most intensive commodity is 3.92)")
            if intensity < MIN_PLAUSIBLE_INTENSITY:
                return False, f"REJECTED: implies {intensity:.6f} kg CO2e/USD, implausibly low"
        return True, "supplier-reported value passed plausibility check"

    def calculate(self, row: Dict[str, Any]) -> Dict[str, Any]:
        cat = row.get("mapped_category") or row.get("scope3_category")
        out = {"calculation_method": "unresolved", "method_priority": 4,
               "activity_value_used": None, "spend_value_used": None,
               "calculated_emissions_kgco2e": None, "calculation_note": "",
               "confidence_level": "none"}

        # ---- 1. supplier-specific
        ok, reason = self.validate_supplier_value(row)
        if ok:
            self.stats["supplier_specific"] += 1
            return {**out, "calculation_method": "supplier_specific", "method_priority": 1,
                    "calculated_emissions_kgco2e": row["supplier_reported_emissions_kgco2e"],
                    "calculation_note": f"Supplier-reported emissions used directly. {reason}",
                    "confidence_level": "high"}
        if row.get("supplier_reported_emissions_kgco2e") is not None:
            self.stats["supplier_value_rejected"] += 1
            out["calculation_note"] = reason + " | fell through to next method. "

        # ---- 2. activity-based
        av = row.get("activity_value")
        au = row.get("activity_unit")
        fv = row.get("factor_value")
        fbasis = row.get("factor_basis")
        if av is not None and au and fv is not None and fbasis == "activity":
            allowed = ACTIVITY_UNIT_OK.get(cat)
            if allowed is None or au in allowed:
                self.stats["activity_based"] += 1
                em = av * fv
                return {**out, "calculation_method": "activity_based", "method_priority": 2,
                        "activity_value_used": av,
                        "calculated_emissions_kgco2e": em,
                        "calculation_note": out["calculation_note"] +
                        f"{av:,.2f} {au} x {fv} kg CO2e/{au} = {em:,.1f} kg CO2e "
                        f"[{row.get('factor_id')}]",
                        "confidence_level": "medium"}
            out["calculation_note"] += (f"activity unit '{au}' not valid for Scope 3 cat {cat}; ")

        # ---- 3. spend-based
        spend = row.get("spend_usd_2022")
        if spend is not None and fv is not None and fbasis in ("spend", "supplier"):
            self.stats["spend_based"] += 1
            em = spend * fv
            return {**out, "calculation_method": "spend_based", "method_priority": 3,
                    "spend_value_used": spend,
                    "calculated_emissions_kgco2e": em,
                    "calculation_note": out["calculation_note"] +
                    f"{spend:,.2f} USD2022 x {fv} kg CO2e/USD = {em:,.1f} kg CO2e "
                    f"[{row.get('factor_id')}]",
                    "confidence_level": "low"}

        # ---- 4. unresolved
        self.stats["unresolved"] += 1
        why = []
        if spend is None:
            why.append("no usable spend")
        if av is None:
            why.append("no usable activity quantity")
        if fv is None:
            why.append("no matched factor")
        return {**out, "calculation_note": out["calculation_note"] +
                "UNRESOLVED: " + ", ".join(why or ["insufficient data"]),
                "confidence_level": "none"}

    def run(self, rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        for r in rows:
            r.update(self.calculate(r))
        return rows
