import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, streamlit as st, plotly.graph_objects as go
from ui.common import (page, disclaimer, pipeline, style, bar, download,
                       GOOD, BLUE, BAD, GREY, DARK)
from config import SCOPE3_CATEGORIES

page("Primary vs Secondary Data")
p = pipeline()
rows, cov = p["rows"], p["coverage"]

st.markdown("**CSRD asks companies to disclose how much of the inventory rests on "
            "supplier-specific data versus industry averages.** This is the metric that shows "
            "whether a footprint is *known* or merely *estimated*.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Emissions from primary data", f"{cov['primary_emissions_pct']:.1f}%")
c2.metric("Spend covered by primary data", f"{cov['primary_spend_pct']:.1f}%")
c3.metric("Suppliers with primary data", cov["suppliers_with_primary"])
c4.metric("Suppliers secondary-only", cov["suppliers_secondary_only"])

c1, c2 = st.columns(2)
with c1:
    st.subheader("Emissions split")
    fig = go.Figure(go.Pie(labels=["Primary", "Secondary"],
                           values=[cov["primary_emissions_pct"], cov["secondary_emissions_pct"]],
                           hole=0.55, marker_colors=[GOOD, BLUE]))
    st.plotly_chart(style(fig, 300), width="stretch")
with c2:
    st.subheader("Rows by data type")
    st.plotly_chart(bar(["primary", "secondary", "unresolved"],
                        [cov["rows_primary"], cov["rows_secondary"], cov["rows_unresolved"]],
                        colours=[GOOD, BLUE, BAD], height=300, ytitle="rows",
                        text=[str(cov["rows_primary"]), str(cov["rows_secondary"]),
                              str(cov["rows_unresolved"])]), width="stretch")

st.subheader("Primary-data coverage by category")
bc = cov["primary_by_category"]
cats = sorted(bc, key=lambda c: -bc[c]["total"])
fig = go.Figure()
fig.add_bar(name="Primary", x=[f"Cat {c}" for c in cats],
            y=[bc[c]["primary"]/1000 for c in cats], marker_color=GOOD)
fig.add_bar(name="Secondary", x=[f"Cat {c}" for c in cats],
            y=[(bc[c]["total"]-bc[c]["primary"])/1000 for c in cats], marker_color=BLUE)
fig.update_layout(barmode="stack")
st.plotly_chart(style(fig, 400, ytitle="t CO₂e"), width="stretch")

df = pd.DataFrame([{"Category": f"Cat {c}", "Description": SCOPE3_CATEGORIES[c][:44],
                    "Total (t)": f"{bc[c]['total']/1000:,.1f}",
                    "Primary (t)": f"{bc[c]['primary']/1000:,.1f}",
                    "Primary %": f"{bc[c]['primary_pct']:.1f}"} for c in cats])
st.dataframe(df, hide_index=True, width="stretch")
download(df, "primary_coverage_by_category.csv")

st.subheader("Improvement path")
target = 30.0
st.progress(min(1.0, cov["primary_emissions_pct"]/target))
st.caption(f"Current primary coverage **{cov['primary_emissions_pct']:.1f}%** of emissions. "
           f"Moving the top 20 supplier×category groups to supplier-specific data would remove "
           f"{p['improvement_summary']['top20_share_of_removable_pct']:.0f}% of all removable "
           f"uncertainty — see **Improvement Priorities**.")
st.warning("Low primary coverage is not a failure of the pipeline — it reflects how much "
           "supplier-specific data actually exists. Reporting it honestly is the point.")
st.divider(); disclaimer()
