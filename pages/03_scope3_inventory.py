import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, streamlit as st, plotly.graph_objects as go
from ui.common import (page, disclaimer, pipeline, sidebar_filters, apply_filters, style,
                       download, total_emissions, METHOD_COLOUR, BLUE, DARK)
from config import SCOPE3_CATEGORIES

page("Scope 3 Inventory")
p = pipeline()
f = sidebar_filters(p["rows"], "inv")
rows = apply_filters(p["rows"], f)
total = total_emissions(rows)
st.caption(f"{len(rows):,} of {len(p['rows']):,} rows match the filters — "
           f"{total/1e6:,.1f} kt CO₂e")

agg = {}
for r in rows:
    c = r.get("mapped_category")
    if not c:
        continue
    d = agg.setdefault(c, {"em": 0.0, "spend": 0.0, "n": 0, "methods": {}})
    d["em"] += r.get("calculated_emissions_kgco2e") or 0.0
    d["spend"] += r.get("spend_usd_2022") or 0.0
    d["n"] += 1
    d["methods"][r["calculation_method"]] = d["methods"].get(r["calculation_method"], 0) + 1

st.subheader("Emissions and spend by category")
cats = sorted(agg, key=lambda c: -agg[c]["em"])
fig = go.Figure()
fig.add_bar(name="Emissions (t CO₂e)", x=[f"Cat {c}" for c in cats],
            y=[agg[c]["em"]/1000 for c in cats], marker_color=DARK)
fig.add_scatter(name="Spend (k USD 2022)", x=[f"Cat {c}" for c in cats],
                y=[agg[c]["spend"]/1000 for c in cats], mode="lines+markers",
                line=dict(color=BLUE, width=2), yaxis="y2")
fig.update_layout(yaxis2=dict(overlaying="y", side="right", title="k USD", showgrid=False))
st.plotly_chart(style(fig, 430, ytitle="t CO₂e"), width="stretch")

st.subheader("Method mix by category")
fig = go.Figure()
for m in ("supplier_specific", "activity_based", "spend_based", "unresolved"):
    fig.add_bar(name=m, x=[f"Cat {c}" for c in cats],
                y=[agg[c]["methods"].get(m, 0) for c in cats],
                marker_color=METHOD_COLOUR[m])
fig.update_layout(barmode="stack")
st.plotly_chart(style(fig, 380, ytitle="transactions"), width="stretch")

st.subheader("Inventory table")
df = pd.DataFrame([{
    "Category": f"Cat {c}", "Description": SCOPE3_CATEGORIES[c],
    "Transactions": agg[c]["n"],
    "Emissions (t CO₂e)": f"{agg[c]['em']/1000:,.1f}",
    "Share %": f"{agg[c]['em']/total*100:,.1f}" if total else "0.0",
    "Spend (USD 2022)": f"{agg[c]['spend']:,.0f}",
    "Intensity (kg/USD)": f"{agg[c]['em']/agg[c]['spend']:,.3f}" if agg[c]["spend"] else "—",
} for c in cats])
st.dataframe(df, hide_index=True, width="stretch", height=440)
download(df, "scope3_inventory_by_category.csv")

st.warning("**Synthetic-data note.** Waste-related categories dominate because the synthetic "
           "ledger pairs large tonnages with DEFRA's landfill factor (586 kg CO₂e/tonne). That "
           "is an artifact of the dataset design, not a claim about any real company's profile.")
st.divider(); disclaimer()
