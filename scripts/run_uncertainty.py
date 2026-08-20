"""
Run uncertainty + improvement analysis on the calculated inventory.
Writes uncertainty_results.csv and improvement_priority_table.csv
Run: python scripts/run_uncertainty.py
"""
import csv, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from model.uncertainty_engine import UncertaintyEngine
from model.improvement_engine import ImprovementEngine
from config import SCOPE3_CATEGORIES

OUT = os.path.join(ROOT, "data", "processed")


def load(name):
    with open(os.path.join(OUT, name), newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ("calculated_emissions_kgco2e", "spend_usd_2022", "overall_data_quality"):
            try:
                r[k] = float(r[k]) if r.get(k) not in ("", None) else None
            except (ValueError, TypeError):
                r[k] = None
        try:
            r["mapped_category"] = int(float(r["mapped_category"]))
        except (ValueError, TypeError, KeyError):
            r["mapped_category"] = None
    return rows


def write(name, rows, cols=None):
    if not rows:
        return
    cols = cols or list(rows[0])
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    print(f"     -> {name} ({len(rows)} rows)")


def run(n=5000):
    rows = load("scope3_calculated_inventory.csv")
    warnings = load("double_counting_warnings.csv")
    ue = UncertaintyEngine()

    print("MONTE CARLO UNCERTAINTY")
    res = ue.run(rows, n)
    print(f"     point estimate   {res['point_estimate']/1000:12,.1f} t CO2e")
    print(f"     mean             {res['mean']/1000:12,.1f} t")
    print(f"     90% CI           {res['p5']/1000:12,.1f} - {res['p95']/1000:,.1f} t")
    print(f"     relative range   {res['relative_range_pct']:12,.1f} %")

    by_cat = ue.by_group(rows, "mapped_category", 1500)
    by_meth = ue.by_group(rows, "calculation_method", 1500)
    by_sup = ue.by_group(rows, "supplier_name", 800)
    drivers = ue.drivers(rows, 12)

    print("\n     uncertainty by method:")
    for d in by_meth:
        print(f"       {str(d['calculation_method']):20s} {d['point_estimate']/1000:10,.1f} t  "
              f"+/-{d['relative_range_pct']:5.1f}%")

    unc_rows = ([{"level": "total", "key": "ALL", **{k: round(v, 1) if isinstance(v, float) else v
                                                     for k, v in res.items()}}]
                + [{"level": "category", "key": d["mapped_category"], **d} for d in by_cat]
                + [{"level": "method", "key": d["calculation_method"], **d} for d in by_meth]
                + [{"level": "supplier", "key": d["supplier_name"], **d} for d in by_sup])
    write("uncertainty_results.csv", unc_rows,
          ["level", "key", "n_rows", "point_estimate", "mean", "p5", "p95",
           "relative_range_pct", "iterations", "median"])
    write("uncertainty_drivers.csv", drivers)

    ie = ImprovementEngine()
    table = ie.run(rows, warnings)
    summ = ie.summary(table)
    print("\nIMPROVEMENT PRIORITIES")
    for k, v in summ.items():
        print(f"     {k:34s} {v}")
    print("\n     top 8 supplier x category groups to engage:")
    for d in table[:8]:
        cat = SCOPE3_CATEGORIES.get(d["scope3_category"], "?")[:28]
        print(f"       {d['priority_rank']:>2}. {d['supplier_name'][:26]:26s} Cat{str(d['scope3_category']):>3} "
              f"{cat:28s} removable {d['uncertainty_removable_kgco2e']/1000:8,.1f} t")
    write("improvement_priority_table.csv", table)
    return res, table


if __name__ == "__main__":
    run()
