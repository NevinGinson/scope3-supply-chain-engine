"""Scope 3 Supply-Chain Emissions Engine — entry point (Home)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
import streamlit as st
from ui.common import (page, disclaimer, pipeline, uncertainty, total_emissions, cat_label,
                       bar, style, METHOD_COLOUR, DQ_COLOUR, BLUE, DARK, GOOD, BAD, GREY)
from config import SCOPE3_CATEGORIES
import plotly.graph_objects as go

page("Scope 3 Supply-Chain Emissions Engine")
p = pipeline()
rows, warnings, cov = p["rows"], p["warnings"], p["coverage"]
total = total_emissions(rows)
avg_dq = sum(r["overall_data_quality"] for r in rows) / len(rows)
cats = {r.get("mapped_category") for r in rows if r.get("mapped_category")}

st.markdown("**From messy supplier spend data to an auditable Scope 3 inventory.**")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Scope 3", f"{total/1e6:,.1f} kt CO₂e")
c2.metric("Transactions", f"{len(rows):,}")
c3.metric("Suppliers", f"{len({r['supplier_key'] for r in rows if r['supplier_key']}):,}")
c4.metric("Categories covered", f"{len(cats)} / 15")
c5.metric("Avg data quality", f"{avg_dq:.2f} / 5", "1 = best", delta_color="off")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Emissions from primary data", f"{cov['primary_emissions_pct']:.1f}%")
c2.metric("From secondary data", f"{cov['secondary_emissions_pct']:.1f}%")
c3.metric("Unresolved rows", f"{cov['rows_unresolved']:,}",
          "reported, not hidden", delta_color="off")
c4.metric("Double-counting warnings", f"{len(warnings):,}",
          f"{sum(1 for w in warnings if w['severity']=='high')} high severity",
          delta_color="off")

st.info("**Scope 3 accounting is not only calculation. It is data cleaning, factor matching, "
        "method selection and auditability.**")

st.divider()
left, right = st.columns([3, 2])

with left:
    st.subheader("Emissions by Scope 3 category")
    bycat = {}
    for r in rows:
        c = r.get("mapped_category")
        if c:
            bycat[c] = bycat.get(c, 0) + (r.get("calculated_emissions_kgco2e") or 0)
    srt = sorted(bycat.items(), key=lambda kv: kv[1])
    st.plotly_chart(bar([f"Cat {c}" for c, _ in srt], [v/1000 for _, v in srt],
                        horizontal=True, height=460, xtitle="t CO₂e",
                        text=[f"{v/1000:,.0f}" for _, v in srt]), width="stretch")

with right:
    st.subheader("Method mix")
    bym = {}
    for r in rows:
        m = r["calculation_method"]
        bym[m] = bym.get(m, 0) + 1
    fig = go.Figure(go.Pie(labels=list(bym), values=list(bym.values()), hole=0.5,
                           marker_colors=[METHOD_COLOUR.get(m, GREY) for m in bym]))
    st.plotly_chart(style(fig, 230), width="stretch")

    st.subheader("Data-quality bands")
    byb = {}
    for r in rows:
        byb[r["data_quality_band"]] = byb.get(r["data_quality_band"], 0) + 1
    order = [b for b in ("High", "Medium", "Low") if b in byb]
    st.plotly_chart(bar(order, [byb[b] for b in order],
                        colours=[DQ_COLOUR[b] for b in order], height=230,
                        ytitle="rows", text=[str(byb[b]) for b in order]), width="stretch")

st.divider()
st.subheader("Uncertainty")
u = uncertainty(3000)
c1, c2, c3 = st.columns(3)
c1.metric("Point estimate", f"{u['point_estimate']/1e6:,.1f} kt CO₂e")
c2.metric("90% confidence interval", f"{u['p5']/1e6:,.0f} – {u['p95']/1e6:,.0f} kt")
c3.metric("Relative range", f"±{u['relative_range_pct']:.0f}%")
st.caption("A single Scope 3 total is a claim the data cannot support. Uncertainty is dominated "
           "by **method**: a spend-based line applies an industry average to an invoice, so two "
           "suppliers with identical spend get identical emissions.")

st.divider()
st.subheader("Where to start")
imp = p["improvements"][:5]
st.dataframe(pd.DataFrame([{
    "Rank": d["priority_rank"], "Supplier": d["supplier_name"],
    "Category": f"Cat {d['scope3_category']}",
    "Emissions (t)": f"{d['emissions_kgco2e']/1000:,.1f}",
    "Removable uncertainty (t)": f"{d['uncertainty_removable_kgco2e']/1000:,.1f}",
    "Action": d["recommended_actions"].split(" | ")[0]} for d in imp]),
    hide_index=True, width="stretch")
s = p["improvement_summary"]
st.success(f"**The top 20 supplier×category groups hold {s['top20_share_of_removable_pct']:.1f}% "
           f"of all removable uncertainty.** That is the argument for targeted supplier "
           f"engagement rather than emailing every supplier.")

st.divider()
disclaimer()
