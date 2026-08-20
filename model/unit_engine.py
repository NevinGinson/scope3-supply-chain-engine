"""
Unit engine — harmonise the unit spellings a procurement export actually contains.

kg / KG / kilogram / t / to / tonne / tonnes / T all mean two things, and DEFRA factors are
quoted per tonne, per tonne.km, per passenger.km, per room.night, per kWh or per litre. A row
whose unit cannot be resolved must NOT be silently calculated - it is marked unresolved.
"""
from __future__ import annotations
from typing import Any, Dict, List, Optional, Tuple

# spelling -> (canonical unit, multiplier to canonical)
UNIT_MAP = {
    # mass -> tonne
    "kg": ("tonne", 0.001), "kgs": ("tonne", 0.001), "kilogram": ("tonne", 0.001),
    "kilograms": ("tonne", 0.001), "kilo": ("tonne", 0.001),
    "t": ("tonne", 1.0), "to": ("tonne", 1.0), "tonne": ("tonne", 1.0),
    "tonnes": ("tonne", 1.0), "ton": ("tonne", 1.0), "tons": ("tonne", 1.0),
    "mt": ("tonne", 1.0),
    # freight work -> tonne.km
    "tonne.km": ("tonne.km", 1.0), "tkm": ("tonne.km", 1.0), "t-km": ("tonne.km", 1.0),
    "t.km": ("tonne.km", 1.0), "tonnekm": ("tonne.km", 1.0), "tonne-km": ("tonne.km", 1.0),
    "kg.km": ("tonne.km", 0.001),
    # passenger work -> passenger.km
    "passenger.km": ("passenger.km", 1.0), "pkm": ("passenger.km", 1.0),
    "p-km": ("passenger.km", 1.0), "p.km": ("passenger.km", 1.0),
    "passengerkm": ("passenger.km", 1.0),
    # nights
    "room.night": ("room.night", 1.0), "night": ("room.night", 1.0),
    "nights": ("room.night", 1.0), "roomnight": ("room.night", 1.0),
    # energy
    "kwh": ("kWh", 1.0), "kw h": ("kWh", 1.0), "kilowatthour": ("kWh", 1.0),
    "mwh": ("kWh", 1000.0), "gj": ("kWh", 277.778),
    # volume
    "litre": ("litre", 1.0), "l": ("litre", 1.0), "liter": ("litre", 1.0),
    "litres": ("litre", 1.0), "liters": ("litre", 1.0), "m3": ("litre", 1000.0),
    # distance (used to build tonne.km)
    "km": ("km", 1.0), "kilometre": ("km", 1.0), "kilometer": ("km", 1.0),
    "kilometres": ("km", 1.0), "mi": ("km", 1.609), "mile": ("km", 1.609),
    "miles": ("km", 1.609), "m": ("km", 0.001),
    # count
    "unit": ("unit", 1.0), "units": ("unit", 1.0), "pcs": ("unit", 1.0), "stk": ("unit", 1.0),
}

class UnitEngine:
    def __init__(self):
        self.stats = {"resolved": 0, "unresolved": 0, "derived_tonne_km": 0, "missing_unit": 0}

    @staticmethod
    def normalise(raw: str) -> Optional[Tuple[str, float]]:
        if not raw:
            return None
        s = str(raw).strip().lower().replace("_", ".").replace(" ", "")
        return UNIT_MAP.get(s)

    def convert(self, qty: Optional[float], unit_raw: str):
        """Returns (value_in_canonical_unit, canonical_unit, note)."""
        if qty is None:
            return None, None, "no quantity"
        got = self.normalise(unit_raw)
        if got is None:
            self.stats["missing_unit" if not unit_raw else "unresolved"] += 1
            return None, None, f"unit not recognised: '{unit_raw}'"
        canon, mult = got
        self.stats["resolved"] += 1
        note = f"{qty} {unit_raw} -> {qty * mult:,.3f} {canon}" if mult != 1.0 else f"{qty} {canon}"
        return qty * mult, canon, note

    def derive_tonne_km(self, mass, mass_unit, distance, distance_unit):
        """Freight rows often give mass + distance instead of tonne.km. Build it."""
        m = self.normalise(mass_unit)
        d = self.normalise(distance_unit)
        if mass is None or distance is None or not m or not d:
            return None, "cannot derive tonne.km (missing mass/distance/unit)"
        if m[0] != "tonne" or d[0] != "km":
            return None, f"cannot derive tonne.km from {m[0]} and {d[0]}"
        tkm = (mass * m[1]) * (distance * d[1])
        self.stats["derived_tonne_km"] += 1
        return tkm, f"derived {tkm:,.1f} tonne.km from {mass}{mass_unit} x {distance}{distance_unit}"

    def run(self, rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        for r in rows:
            val, canon, note = self.convert(r.get("quantity"), r.get("unit_raw"))
            r["activity_value"] = val
            r["activity_unit"] = canon
            r["unit_note"] = note
            # freight: if no usable tonne.km yet, try to build it from mass x distance
            if r.get("scope3_category") in (4, 9) and canon != "tonne.km":
                tkm, dnote = self.derive_tonne_km(
                    r.get("mass"), r.get("mass_unit_raw"), r.get("distance"), r.get("distance_unit_raw"))
                if tkm is not None:
                    r["activity_value"] = tkm
                    r["activity_unit"] = "tonne.km"
                    r["unit_note"] = dnote
        return rows
