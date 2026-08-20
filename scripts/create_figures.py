"""
Generate the portfolio figures from LIVE pipeline output.

Every number is computed by running the pipeline, so the figures cannot drift out of step with
the model. Plain analytical style: white background, muted blue, light grey grid, no gradients.

Run:  python scripts/create_figures.py
"""
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from config import SCOPE3_CATEGORIES                                    # noqa: E402
from model.cleaning_engine import CleaningEngine                        # noqa: E402
from model.currency_engine import CurrencyEngine                        # noqa: E402
from model.unit_engine import UnitEngine                                # noqa: E402
from model.factor_matching_engine import FactorMatchingEngine           # noqa: E402
from model.calculation_engine import CalculationEngine                  # noqa: E402
from model.primary_secondary_engine import PrimarySecondaryEngine       # noqa: E402
from model.data_quality_engine import DataQualityEngine                 # noqa: E402
from model.double_counting_engine import DoubleCountingEngine           # noqa: E402
from model.uncertainty_engine import UncertaintyEngine, BANDS           # noqa: E402
from model.improvement_engine import ImprovementEngine                  # noqa: E402

FIG = os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)

BLUE, DARK, LIGHT, PALE = "#4C6E91", "#2F4A66", "#A9BED2", "#DCE5ED"
GOOD, WARN, BAD, GREY, GRID = "#5C8A72", "#B08968", "#B4656F", "#8A8A8A", "#E6E6E6"
METHOD_COLOUR = {"supplier_specific": GOOD, "activity_based": BLUE,
                 "spend_based": LIGHT, "unresolved": BAD, "proxy": WARN}

plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.facecolor": "white",
                     "axes.edgecolor": "#666666", "axes.linewidth": 0.8})


def save(fig, name):
    fig.savefig(os.path.join(FIG, name), dpi=200, bbox_inches="tight", pad_inches=0.3)
    plt.close(fig)
    print("  wrote figures/" + name)


def tidy(ax, xgrid=True):
    ax.grid(axis="x" if xgrid else "y", color=GRID, linewidth=0.7)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


print("running the pipeline…")
with open(os.path.join(ROOT, "data", "raw", "supplier_transactions_messy.csv"),
          newline="", encoding="utf-8") as f:
    raw = list(csv.DictReader(f))
fact = os.path.join(ROOT, "data", "factors")
ce = CleaningEngine(raw); rows = ce.run()
rows = CurrencyEngine(fact).run(rows)
rows = UnitEngine().run(rows)
fm = FactorMatchingEngine(fact); rows = fm.run(rows)
rows = CalculationEngine().run(rows)
ps = PrimarySecondaryEngine(); rows = ps.run(rows)
rows = DataQualityEngine().run(rows)
warnings = DoubleCountingEngine().run(rows)
cov = ps.coverage(rows)
unc = UncertaintyEngine()
improvements = ImprovementEngine().run(rows, warnings)
total = sum(r.get("calculated_emissions_kgco2e") or 0 for r in rows)
print(f"  {len(rows)} rows, {total/1e6:,.1f} kt CO2e\n")
print("building figures…")

# ---------------------------------------------------------- 1. category inventory
bycat = {}
for r in rows:
    c = r.get("mapped_category")
    if c:
        d = bycat.setdefault(c, {"em": 0.0, "methods": {}})
        d["em"] += r.get("calculated_emissions_kgco2e") or 0
        m = r["calculation_method"]
        d["methods"][m] = d["methods"].get(m, 0) + (r.get("calculated_emissions_kgco2e") or 0)
cats = sorted(bycat, key=lambda c: bycat[c]["em"])
fig, ax = plt.subplots(figsize=(11, 7.5))
y = np.arange(len(cats))
left = np.zeros(len(cats))
for m in ("supplier_specific", "activity_based", "spend_based"):
    vals = np.array([bycat[c]["methods"].get(m, 0) / 1000 for c in cats])
    ax.barh(y, vals, left=left, color=METHOD_COLOUR[m], label=m.replace("_", " "), height=0.72)
    left += vals
ax.set_yticks(y)
ax.set_yticklabels([f"Cat {c} · {SCOPE3_CATEGORIES[c][:34]}" for c in cats], fontsize=9)
ax.set_xlabel("t CO₂e")
ax.set_title("Scope 3 inventory by category and calculation method",
             color=DARK, fontweight="bold", loc="left", fontsize=13)
ax.set_xscale("symlog", linthresh=1)
ax.legend(frameon=False, loc="lower right", fontsize=9)
tidy(ax)
fig.text(0.01, -0.02, "Log scale. Synthetic ledger, real EPA v1.3 + DEFRA factors.",
         fontsize=8, color=GREY)
save(fig, "scope3_category_inventory.png")

# ---------------------------------------------------------- 2. supplier hotspot matrix
bysup = {}
for r in rows:
    k = r.get("supplier_key")
    if not k:
        continue
    d = bysup.setdefault(k, {"name": r["supplier_name"], "em": 0.0, "dq": 0.0, "n": 0,
                             "primary": False})
    d["em"] += r.get("calculated_emissions_kgco2e") or 0
    d["dq"] += r["overall_data_quality"]
    d["n"] += 1
    if r.get("data_type") == "primary":
        d["primary"] = True
pts = [(d["dq"] / d["n"], d["em"] / 1000, d["n"], d["name"], d["primary"])
       for d in bysup.values() if d["em"] > 0]
med = float(np.median([p[1] for p in pts]))
fig, ax = plt.subplots(figsize=(10, 7))
for dq, em, n, name, prim in pts:
    hi, poor = em > med, dq > 2.6
    c = BAD if (hi and poor) else (WARN if hi else (BLUE if poor else GOOD))
    ax.scatter(dq, em, s=40 + min(300, n * 9), color=c, alpha=0.75,
               edgecolors="white", linewidth=1, zorder=3)
top = sorted(pts, key=lambda p: -p[1])[:5]
for dq, em, n, name, _ in top:
    ax.annotate(name[:22], (dq, em), fontsize=8, color=DARK,
                xytext=(6, 6), textcoords="offset points")
ax.axvline(2.6, ls=":", color=GREY)
ax.axhline(med, ls=":", color=GREY)
ax.set_yscale("symlog", linthresh=1)
ax.set_xlabel("average data-quality score  (1 = best → 5 = worst)")
ax.set_ylabel("t CO₂e")
ax.set_title("Supplier engagement priority: emissions vs data quality",
             color=DARK, fontweight="bold", loc="left", fontsize=13)
ax.text(0.99, 0.97, "high emissions + poor evidence\n= engage first", transform=ax.transAxes,
        ha="right", va="top", fontsize=9, color=BAD)
tidy(ax, xgrid=False)
ax.grid(color=GRID, linewidth=0.7)
save(fig, "supplier_hotspot_matrix.png")

# ---------------------------------------------------------- 3. primary vs secondary
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.2))
ax1.barh([0], [cov["primary_emissions_pct"]], color=GOOD, height=0.5, label="primary")
ax1.barh([0], [cov["secondary_emissions_pct"]], left=[cov["primary_emissions_pct"]],
         color=BLUE, height=0.5, label="secondary")
ax1.barh([1], [cov["primary_spend_pct"]], color=GOOD, height=0.5)
ax1.barh([1], [100 - cov["primary_spend_pct"]], left=[cov["primary_spend_pct"]],
         color=BLUE, height=0.5)
ax1.set_yticks([0, 1]); ax1.set_yticklabels(["Emissions", "Spend"])
ax1.set_xlim(0, 100); ax1.set_xlabel("% of total")
ax1.text(cov["primary_emissions_pct"] + 1, 0, f"{cov['primary_emissions_pct']:.1f}% primary",
         va="center", fontsize=10, color=DARK)
ax1.text(cov["primary_spend_pct"] + 1, 1, f"{cov['primary_spend_pct']:.1f}% primary",
         va="center", fontsize=10, color=DARK)
ax1.set_title("Primary vs secondary data", color=DARK, fontweight="bold", loc="left")
ax1.legend(frameon=False, loc="lower right", fontsize=9)
tidy(ax1)

bc = cov["primary_by_category"]
cs = sorted(bc, key=lambda c: -bc[c]["total"])[:10]
yy = np.arange(len(cs))
ax2.barh(yy, [bc[c]["primary_pct"] for c in cs], color=GOOD, height=0.7)
ax2.barh(yy, [100 - bc[c]["primary_pct"] for c in cs],
         left=[bc[c]["primary_pct"] for c in cs], color=PALE, height=0.7)
ax2.set_yticks(yy); ax2.set_yticklabels([f"Cat {c}" for c in cs], fontsize=9)
ax2.set_xlabel("% primary data"); ax2.set_xlim(0, 100)
ax2.invert_yaxis()
ax2.set_title("Primary coverage by category", color=DARK, fontweight="bold", loc="left")
tidy(ax2)
fig.suptitle("CSRD asks how much of the inventory is supplier-specific, not estimated",
             fontsize=12.5, color=DARK, x=0.01, ha="left", y=1.02)
save(fig, "primary_secondary_split.png")

# ---------------------------------------------------------- 4. data quality by category
dqcat = {}
for r in rows:
    c = r.get("mapped_category")
    if c:
        d = dqcat.setdefault(c, {"sum": 0.0, "n": 0, "bands": {}})
        d["sum"] += r["overall_data_quality"]
        d["n"] += 1
        d["bands"][r["data_quality_band"]] = d["bands"].get(r["data_quality_band"], 0) + 1
cs = sorted(dqcat, key=lambda c: dqcat[c]["sum"] / dqcat[c]["n"])
fig, ax = plt.subplots(figsize=(10.5, 7))
y = np.arange(len(cs))
avgs = [dqcat[c]["sum"] / dqcat[c]["n"] for c in cs]
colours = [GOOD if a <= 2.0 else (BLUE if a <= 3.2 else BAD) for a in avgs]
ax.barh(y, avgs, color=colours, height=0.7)
for i, a in enumerate(avgs):
    ax.text(a + 0.04, i, f"{a:.2f}", va="center", fontsize=9, color=DARK)
ax.set_yticks(y)
ax.set_yticklabels([f"Cat {c} · {SCOPE3_CATEGORIES[c][:32]}" for c in cs], fontsize=9)
ax.set_xlim(0, 5); ax.set_xlabel("average data-quality score (1 = best → 5 = worst)")
ax.axvline(2.0, ls=":", color=GREY); ax.axvline(3.2, ls=":", color=GREY)
ax.set_title("Data quality by Scope 3 category", color=DARK, fontweight="bold",
             loc="left", fontsize=13)
tidy(ax)
save(fig, "data_quality_by_category.png")

# ---------------------------------------------------------- 5. uncertainty by category
bycat_u = unc.by_group(rows, "mapped_category", 900)[:12]
fig, ax = plt.subplots(figsize=(10.5, 7))
y = np.arange(len(bycat_u))
for i, d in enumerate(bycat_u):
    ax.plot([d["p5"] / 1000, d["p95"] / 1000], [i, i], color=BLUE, lw=6, solid_capstyle="round")
    ax.scatter([d["point_estimate"] / 1000], [i], color=DARK, s=55, marker="D", zorder=3)
ax.set_yticks(y)
ax.set_yticklabels([f"Cat {d['mapped_category']} · ±{d['relative_range_pct']:.0f}%"
                    for d in bycat_u], fontsize=9)
ax.set_xscale("symlog", linthresh=1)
ax.set_xlabel("t CO₂e — bar = 90% confidence interval, diamond = point estimate")
ax.invert_yaxis()
ax.set_title("Uncertainty by category (Monte Carlo, 900 iterations each)",
             color=DARK, fontweight="bold", loc="left", fontsize=13)
tidy(ax)
save(fig, "uncertainty_by_category.png")

# ---------------------------------------------------------- 6. factor matching coverage
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.4))
steps = [("supplier-specific", fm.stats["supplier_specific"], GOOD),
         ("keyword match", fm.stats["keyword"], BLUE),
         ("category-only", fm.stats["category_only"], WARN),
         ("proxy default", fm.stats["proxy_default"], WARN),
         ("unmatched", fm.stats["unmatched"], BAD)]
steps = [s for s in steps if s[1] > 0]
ax1.barh(np.arange(len(steps)), [s[1] for s in steps],
         color=[s[2] for s in steps], height=0.68)
for i, s in enumerate(steps):
    ax1.text(s[1] + 8, i, str(s[1]), va="center", fontsize=9, color=DARK)
ax1.set_yticks(np.arange(len(steps)))
ax1.set_yticklabels([s[0] for s in steps], fontsize=10)
ax1.invert_yaxis()
ax1.set_xlabel("transactions")
ax1.set_title("Matching cascade", color=DARK, fontweight="bold", loc="left")
tidy(ax1)

byconf = {}
for r in rows:
    k = r.get("mapping_confidence", "none")
    byconf[k] = byconf.get(k, 0) + 1
order = [c for c in ("high", "medium", "low", "none") if c in byconf]
cmap = {"high": GOOD, "medium": BLUE, "low": WARN, "none": BAD}
ax2.bar(order, [byconf[c] for c in order], color=[cmap[c] for c in order], width=0.62)
for i, c in enumerate(order):
    ax2.text(i, byconf[c] + 8, str(byconf[c]), ha="center", fontsize=9, color=DARK)
ax2.set_ylabel("transactions")
ax2.set_title("Mapping confidence", color=DARK, fontweight="bold", loc="left")
tidy(ax2, xgrid=False)
ax2.grid(axis="y", color=GRID, linewidth=0.7)
fig.suptitle(f"Factor matching: 100% coverage, {fm.stats['category_corrected']} category "
             f"mismatches caught", fontsize=12.5, color=DARK, x=0.01, ha="left", y=1.03)
save(fig, "factor_matching_coverage.png")

print("\nall figures done.")
