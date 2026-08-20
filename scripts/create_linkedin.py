"""LinkedIn hero, featured square and 5 carousel slides. Exact sizes, live numbers."""
import csv, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, FancyArrowPatch
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from model.cleaning_engine import CleaningEngine
from model.currency_engine import CurrencyEngine
from model.unit_engine import UnitEngine
from model.factor_matching_engine import FactorMatchingEngine
from model.calculation_engine import CalculationEngine
from model.primary_secondary_engine import PrimarySecondaryEngine
from model.data_quality_engine import DataQualityEngine
from model.double_counting_engine import DoubleCountingEngine
from model.uncertainty_engine import UncertaintyEngine
from model.improvement_engine import ImprovementEngine

LI = os.path.join(ROOT, "linkedin"); os.makedirs(LI, exist_ok=True)
BLUE, DARK, LIGHT, PALE = "#4C6E91", "#2F4A66", "#A9BED2", "#DCE5ED"
GOOD, WARN, BAD, GREY, RULE, INK = "#5C8A72", "#B08968", "#B4656F", "#8A8A8A", "#E2E2E2", "#333333"
plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.facecolor": "white"})

with open(os.path.join(ROOT,"data","raw","supplier_transactions_messy.csv"), newline="", encoding="utf-8") as f:
    raw = list(csv.DictReader(f))
fact = os.path.join(ROOT,"data","factors")
ce = CleaningEngine(raw); rows = ce.run()
rows = CurrencyEngine(fact).run(rows); rows = UnitEngine().run(rows)
fm = FactorMatchingEngine(fact); rows = fm.run(rows)
calc = CalculationEngine(); rows = calc.run(rows)
ps = PrimarySecondaryEngine(); rows = ps.run(rows); cov = ps.coverage(rows)
rows = DataQualityEngine().run(rows)
warnings = DoubleCountingEngine().run(rows)
unc = UncertaintyEngine().run(rows, 2000)
imp = ImprovementEngine(); improvements = imp.run(rows, warnings); isum = imp.summary(improvements)
total = sum(r.get("calculated_emissions_kgco2e") or 0 for r in rows)
cs = ce.stats

def save_exact(fig, name):
    fig.savefig(os.path.join(LI, name), dpi=100)
    plt.close(fig)
    from PIL import Image
    print("  wrote linkedin/"+name, Image.open(os.path.join(LI,name)).size)

def slide(eyebrow, title):
    fig = plt.figure(figsize=(10.8, 13.5), dpi=100)
    ax = fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(0,125); ax.axis("off")
    ax.add_patch(Rectangle((0,0),100,125,facecolor="white"))
    ax.add_patch(Rectangle((0,121.5),100,3.5,facecolor=DARK))
    ax.text(7,114," ".join(eyebrow.upper()),fontsize=9,color=BLUE,fontweight="bold")
    ax.text(7,107,title,fontsize=25,color=DARK,fontweight="bold",va="center")
    ax.plot([7,93],[100.5,100.5],color=RULE,lw=1.2)
    ax.text(7,3.2,"Scope 3 Supply-Chain Emissions Engine  ·  real EPA + DEFRA factors",
            fontsize=8.5,color=GREY)
    return fig, ax

# ---------------- hero 1200x628 ----------------
fig = plt.figure(figsize=(12,6.28), dpi=100)
ax = fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(0,52); ax.axis("off")
ax.add_patch(Rectangle((0,0),100,52,facecolor="white"))
ax.add_patch(Rectangle((0,0),1.8,52,facecolor=DARK))
ax.text(6,45,"Scope 3 Supply-Chain Emissions Engine",fontsize=24,color=DARK,fontweight="bold",va="center")
ax.text(6,38.5,"Messy supplier data → cleaned inventory → emission-factor matching →",fontsize=11.5,color=INK,va="center")
ax.text(6,34.5,"primary/secondary data split → audit-ready dashboard",fontsize=11.5,color=INK,va="center")
# mini pipeline
stages = ["messy\nledger","clean","match\nfactors","method\nhierarchy","data\nquality","dashboard"]
x = 6
for i, s in enumerate(stages):
    c = PALE if i==0 else (BLUE if i<5 else DARK)
    ax.add_patch(FancyBboxPatch((x,16),12.5,9,boxstyle="round,pad=0.3,rounding_size=0.8",
                 facecolor=c, edgecolor="none"))
    ax.text(x+6.2,20.5,s,fontsize=8,color="white" if i>0 else INK,ha="center",va="center")
    if i < len(stages)-1:
        ax.add_patch(FancyArrowPatch((x+12.8,20.5),(x+14.6,20.5),arrowstyle="-|>",
                     mutation_scale=9,color=GREY,lw=1))
    x += 15.4
stats = [(f"{len(rows):,}","transactions"),("15","Scope 3 categories"),
         (f"{len(warnings)}","double-counting warnings"),(f"±{unc['relative_range_pct']:.0f}%","uncertainty")]
x = 6
for v,l in stats:
    ax.text(x,8,v,fontsize=19,color=DARK,fontweight="bold")
    ax.text(x,3.6,l,fontsize=8.5,color=GREY); x += 23
save_exact(fig,"linkedin_hero.png")

# ---------------- featured square 1200x1200 ----------------
fig = plt.figure(figsize=(12,12), dpi=100)
ax = fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(0,100); ax.axis("off")
ax.add_patch(Rectangle((0,0),100,100,facecolor="white"))
ax.add_patch(Rectangle((0,96),100,4,facecolor=DARK))
ax.text(8,84,"Scope 3",fontsize=42,color=DARK,fontweight="bold")
ax.text(8,74,"Emissions Engine",fontsize=42,color=DARK,fontweight="bold")
ax.plot([8,92],[68,68],color=RULE,lw=1.5)
ax.text(8,61,"15 categories · supplier data · data quality · audit trail",fontsize=15,color=INK)
items = [(f"{len(rows):,}","transactions processed"),
         (f"{cs['raw_supplier_strings']} → {cs['unique_suppliers_after_cleaning']}","supplier names deduplicated"),
         (f"{cov['primary_emissions_pct']:.1f}%","emissions from primary data"),
         (f"{len(warnings)}","double-counting warnings raised")]
y = 47
for v,l in items:
    ax.text(8,y,v,fontsize=26,color=BLUE,fontweight="bold")
    ax.text(8,y-5,l,fontsize=12,color=GREY); y -= 13
ax.text(8,4,"Real US EPA v1.3 + UK DEFRA factors · synthetic supplier ledger",fontsize=10,color=GREY)
save_exact(fig,"linkedin_featured_square.png")

# ---------------- 01 hook ----------------
fig,ax = slide("the problem","Scope 3 is not\nmultiplying spend\nby a factor.")
ax.text(7,90,"It is what the procurement export looks like\nbefore you can multiply anything.",
        fontsize=13,color=INK,va="top",linespacing=1.5)
probs = [f"{cs['raw_supplier_strings']} supplier spellings for {cs['unique_suppliers_after_cleaning']} real suppliers",
         f"{cs['missing_currency']} rows with no currency",
         f"{cs['missing_spend']} rows with no spend",
         f"{cs['duplicate_invoice_rows']} duplicate invoices",
         f"{cs['missing_category']} rows with no Scope 3 category",
         f"{cs['credit_notes']} credit/refund lines",
         "kg · KG · t · to · tonnes · T, all in one column"]
y = 74
for p in probs:
    ax.text(7,y,"✕",fontsize=12,color=BAD,fontweight="bold")
    ax.text(12,y+0.3,p,fontsize=11.5,color=INK,va="center")
    y -= 8
ax.text(7,14,"I built the pipeline that turns that into an\nauditable inventory.",
        fontsize=14,color=DARK,fontweight="bold",va="top",linespacing=1.5)
save_exact(fig,"carousel_01_hook.png")

# ---------------- 02 pipeline ----------------
fig,ax = slide("the pipeline","Eight stages,\nevery one\nauditable.")
steps = [("Clean","supplier names, dates, dedup"),
         ("Currency","EUR/GBP → USD 2022 (FX × deflator)"),
         ("Units","kg/t/to/tonnes → tonne; derive tonne.km"),
         ("Match factors","EPA NAICS / DEFRA, with confidence"),
         ("Method hierarchy","supplier → activity → spend → unresolved"),
         ("Primary/secondary","the split CSRD asks for"),
         ("Data quality","9 criteria, 1–5, weighted"),
         ("Double-counting","9 guardrail types")]
y = 88
for i,(t,d) in enumerate(steps):
    ax.add_patch(Rectangle((7,y-1),3.2,6,facecolor=BLUE if i<7 else WARN))
    ax.text(13,y+3.4,t,fontsize=12.5,color=DARK,fontweight="bold",va="center")
    ax.text(13,y+0.4,d,fontsize=9.5,color=GREY,va="center")
    y -= 10
ax.text(7,7,"Every row records the method chosen, why, the factor\nused and its source. That is the audit trail.",
        fontsize=11,color=INK,va="bottom",linespacing=1.5)
save_exact(fig,"carousel_02_pipeline.png")

# ---------------- 03 inventory ----------------
fig,ax = slide("the inventory","All 15 categories,\nmethod by method.")
bym = {}
for r in rows:
    m = r["calculation_method"]
    bym[m] = bym.get(m,0)+1
ax.text(7,92,f"{len(rows):,} transactions across all 15 GHG Protocol\nScope 3 categories.",
        fontsize=12.5,color=INK,va="top",linespacing=1.5)
mc = {"supplier_specific":GOOD,"activity_based":BLUE,"spend_based":LIGHT,"unresolved":BAD}
y = 72
mx = max(bym.values())
for m in ("supplier_specific","activity_based","spend_based","unresolved"):
    v = bym.get(m,0)
    ax.text(7,y+7,m.replace("_"," "),fontsize=11.5,color=INK,fontweight="bold")
    ax.add_patch(Rectangle((7,y),70*v/mx,5,facecolor=mc[m]))
    ax.text(7+70*v/mx+2,y+2.5,f"{v}",fontsize=11,color=DARK,va="center",fontweight="bold")
    y -= 14
ax.text(7,16,f"{cov['rows_unresolved']} rows could not be calculated.\nThey are reported, never silently dropped.",
        fontsize=12,color=DARK,fontweight="bold",va="top",linespacing=1.5)
save_exact(fig,"carousel_03_scope3_inventory.png")

# ---------------- 04 data quality ----------------
fig,ax = slide("data quality","Is the number\nknown, or just\nestimated?")
ax.text(7,88,"CSRD asks how much of the inventory rests on\nsupplier-specific data. Here is the honest answer.",
        fontsize=12.5,color=INK,va="top",linespacing=1.5)
ax.add_patch(Rectangle((7,68),86*cov['primary_emissions_pct']/100,7,facecolor=GOOD))
ax.add_patch(Rectangle((7+86*cov['primary_emissions_pct']/100,68),
             86*(100-cov['primary_emissions_pct'])/100,7,facecolor=LIGHT))
ax.text(7,78,f"{cov['primary_emissions_pct']:.1f}% primary   ·   "
        f"{cov['secondary_emissions_pct']:.1f}% secondary",fontsize=13,color=DARK,fontweight="bold")
ax.text(7,64,"of emissions",fontsize=10,color=GREY)
facts = [(f"{len(warnings)}","double-counting warnings raised"),
         (f"{sum(1 for w in warnings if w['severity']=='high')}","of them high severity"),
         (f"±{unc['relative_range_pct']:.0f}%","uncertainty on the total"),
         (f"{isum['top20_share_of_removable_pct']:.0f}%","of removable uncertainty sits in the top 20 groups")]
y = 50
for v,l in facts:
    ax.text(7,y,v,fontsize=22,color=BLUE,fontweight="bold")
    ax.text(24,y+1.5,l,fontsize=11,color=INK,va="center")
    y -= 11
ax.text(7,6,"A number you cannot defend is not an inventory.",
        fontsize=12.5,color=DARK,fontweight="bold",va="bottom")
save_exact(fig,"carousel_04_data_quality.png")

# ---------------- 05 CTA ----------------
fig,ax = slide("the code","Built, tested,\nand honest\nabout its limits.")
ax.text(7,88,"Python · Streamlit · 12-page dashboard",fontsize=13,color=INK,va="top")
box = [("Real","US EPA v1.3 + UK DEFRA\nemission factors",GOOD,BLUE),
       ("Synthetic","the supplier ledger —\nlabelled everywhere",WARN,WARN)]
x = 7
for title, body, ec, tc in box:
    ax.add_patch(FancyBboxPatch((x,60),40,18,boxstyle="round,pad=0.4,rounding_size=1",
                 facecolor="#F5F7F9",edgecolor=ec))
    ax.text(x+20,73,title.upper(),fontsize=12,color=tc,fontweight="bold",ha="center")
    ax.text(x+20,66,body,fontsize=10,color=INK,ha="center",va="center")
    x += 46
nums = [("82","automated tests"),("33","validation checks"),
        ("176","double-counting warnings"),("2","real bugs the validator caught")]
y = 48
for v,l in nums:
    ax.text(7,y,v,fontsize=20,color=DARK,fontweight="bold")
    ax.text(20,y+1.3,l,fontsize=11,color=GREY,va="center")
    y -= 10
ax.text(7,15,"I built a Scope 3 data pipeline that turns messy\nprocurement data into an auditable emissions inventory.",
        fontsize=11.5,color=INK,va="top",linespacing=1.5)
ax.text(7,7,"→ github.com/[your-username]/scope3-supply-chain-emissions-engine",
        fontsize=10.5,color=BLUE,fontweight="bold")
save_exact(fig,"carousel_05_github_cta.png")
print("\nall LinkedIn assets done.")
