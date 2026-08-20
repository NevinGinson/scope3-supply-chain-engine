"""
Currency engine — convert spend to the EPA factor's base currency and price year.

EPA v1.3 factors are kg CO2e per **2022 USD, purchaser price**. Spend booked in 2024 EUR must
be BOTH converted (EUR->USD) and deflated (2024 -> 2022 USD) before the factor is applied.
Skipping the deflation step is one of the most common Scope 3 errors, and it biases the
inventory upward for recent, inflated spend.

    spend_usd_2022 = spend_raw * fx_rate(currency, year) * deflator(price_year -> 2022)
"""
from __future__ import annotations
import csv, os
from typing import Any, Dict, List, Optional

class CurrencyEngine:
    BASE_CURRENCY = "USD"
    BASE_YEAR = 2022

    def __init__(self, factors_dir: str, default_currency: str = "EUR"):
        self.default_currency = default_currency
        self.fx: Dict[tuple, Dict[str, float]] = {}
        with open(os.path.join(factors_dir, "currency_inflation_rates.csv"),
                  newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                self.fx[(r["currency"], int(r["year"]))] = {
                    "rate_to_usd": float(r["rate_to_usd"]),
                    "deflator": float(r["us_deflator_to_2022"]),
                }
        self.years = sorted({y for _, y in self.fx})
        self.stats = {"converted": 0, "currency_assumed": 0, "year_assumed": 0, "unconvertible": 0}

    def _lookup(self, currency: str, year: int) -> Optional[Dict[str, float]]:
        if (currency, year) in self.fx:
            return self.fx[(currency, year)]
        # fall back to the nearest year we have for that currency
        cand = [y for c, y in self.fx if c == currency]
        if not cand:
            return None
        nearest = min(cand, key=lambda y: abs(y - (year or self.BASE_YEAR)))
        return self.fx[(currency, nearest)]

    def convert(self, spend: Optional[float], currency: str, price_year, fallback_year=None):
        """Returns (spend_usd_2022, note, assumptions, currency_used, year_used)."""
        if spend is None:
            return None, "no spend value", [], (currency or "").strip().upper(), price_year
        assumptions = []
        cur = (currency or "").strip().upper()
        if not cur:
            cur = self.default_currency
            assumptions.append(f"currency missing - assumed {cur}")
            self.stats["currency_assumed"] += 1
        yr = int(price_year) if price_year else (int(fallback_year) if fallback_year else None)
        if yr is None:
            yr = self.BASE_YEAR
            assumptions.append(f"price year missing - assumed {yr}")
            self.stats["year_assumed"] += 1
        row = self._lookup(cur, yr)
        if row is None:
            self.stats["unconvertible"] += 1
            return None, f"no FX rate for {cur}", assumptions, cur, yr
        usd = spend * row["rate_to_usd"]
        usd_2022 = usd * row["deflator"]
        self.stats["converted"] += 1
        note = (f"{spend:,.2f} {cur} {yr} x {row['rate_to_usd']} FX "
                f"x {row['deflator']} deflator = {usd_2022:,.2f} USD2022")
        return usd_2022, note, assumptions, cur, yr

    def run(self, rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        for r in rows:
            usd, note, assumptions, cur_used, yr_used = self.convert(
                r.get("spend_amount"), r.get("currency"), r.get("price_year"), r.get("year"))
            # write the ASSUMED currency/year back onto the row. Leaving the field blank while
            # exporting a converted USD figure makes the row untraceable - an auditor cannot
            # see which currency produced the number. The assumption is kept visible in
            # currency_assumed / cleaning_notes.
            r["currency_assumed"] = bool(cur_used and not (r.get("currency") or "").strip())
            r["price_year_assumed"] = bool(yr_used and not r.get("price_year"))
            if cur_used:
                r["currency"] = cur_used
            if yr_used:
                r["price_year"] = yr_used
            r["spend_usd_2022"] = usd
            r["currency_converted"] = bool(usd is not None)
            r["price_year_adjusted"] = True if usd is not None else False
            r["currency_note"] = note
            if assumptions:
                r["cleaning_notes"] = "; ".join(filter(None, [r.get("cleaning_notes", "")] + assumptions))
        return rows
