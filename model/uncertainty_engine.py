"""
Uncertainty engine — how wrong could the inventory be?

A single Scope 3 total is a claim the data cannot support. Uncertainty is dominated by
METHOD, not by arithmetic: a spend-based line is an industry average applied to an invoice,
so two suppliers with identical spend get identical emissions, which is obviously wrong.

Relative standard deviation by method (config.UNCERTAINTY):
  supplier_specific 0.15   activity_based 0.30   spend_based 0.60   proxy mapping 0.90

Proxy/low-confidence mappings are escalated to the proxy band regardless of method.
Monte Carlo uses a lognormal draw per row (emissions cannot be negative) with a fixed seed,
so the result is reproducible.
"""
from __future__ import annotations
import math
import random
from typing import Any, Dict, List

BANDS = {"supplier_specific": 0.15, "activity_based": 0.30, "spend_based": 0.60, "proxy": 0.90}


class UncertaintyEngine:
    def __init__(self, seed: int = 42):
        self.seed = seed

    @staticmethod
    def rsd_for(row: Dict[str, Any]) -> float:
        """Relative standard deviation for one row, from its method and mapping confidence."""
        m = row.get("calculation_method")
        if m == "unresolved":
            return 0.0
        if row.get("mapping_confidence") in ("low", "none"):
            return BANDS["proxy"]
        return BANDS.get(m, BANDS["proxy"])

    def run(self, rows: List[Dict[str, Any]], n: int = 5000) -> Dict[str, Any]:
        rnd = random.Random(self.seed)
        live = [(r.get("calculated_emissions_kgco2e") or 0.0, self.rsd_for(r))
                for r in rows if r.get("calculated_emissions_kgco2e")]
        point = sum(v for v, _ in live)

        totals = []
        for _ in range(n):
            t = 0.0
            for mean, rsd in live:
                if rsd <= 0 or mean <= 0:
                    t += mean
                    continue
                # lognormal with the given mean and relative standard deviation
                sigma = math.sqrt(math.log(1 + rsd * rsd))
                mu = math.log(mean) - 0.5 * sigma * sigma
                t += math.exp(rnd.gauss(mu, sigma))
            totals.append(t)
        totals.sort()

        def pct(p):
            return totals[min(len(totals) - 1, int(len(totals) * p))]

        mean_t = sum(totals) / len(totals)
        return {"iterations": n, "point_estimate": point, "mean": mean_t,
                "median": pct(0.50), "p5": pct(0.05), "p95": pct(0.95),
                "relative_range_pct": round((pct(0.95) - pct(0.05)) / mean_t * 100, 1) if mean_t else 0.0,
                "samples_min": totals[0], "samples_max": totals[-1]}

    def by_group(self, rows, key: str, n: int = 1500):
        """Uncertainty per category / supplier / method."""
        groups: Dict[Any, List] = {}
        for r in rows:
            if r.get("calculated_emissions_kgco2e"):
                groups.setdefault(r.get(key), []).append(r)
        out = []
        for k, grp in groups.items():
            if k is None or k == "":
                continue
            res = self.run(grp, n)
            out.append({key: k, "n_rows": len(grp), "point_estimate": res["point_estimate"],
                        "mean": res["mean"], "p5": res["p5"], "p95": res["p95"],
                        "relative_range_pct": res["relative_range_pct"]})
        return sorted(out, key=lambda d: -d["point_estimate"])

    def drivers(self, rows, top: int = 12):
        """Which rows contribute most ABSOLUTE uncertainty (emissions x rsd)."""
        d = []
        for r in rows:
            em = r.get("calculated_emissions_kgco2e") or 0.0
            rsd = self.rsd_for(r)
            if em and rsd:
                d.append({"transaction_id": r.get("transaction_id"),
                          "supplier_name": r.get("supplier_name"),
                          "scope3_category": r.get("mapped_category"),
                          "calculation_method": r.get("calculation_method"),
                          "emissions_kgco2e": em, "rsd": rsd,
                          "absolute_uncertainty_kgco2e": em * rsd})
        return sorted(d, key=lambda x: -x["absolute_uncertainty_kgco2e"])[:top]
