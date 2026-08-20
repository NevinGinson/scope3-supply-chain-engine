import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, streamlit as st, plotly.graph_objects as go
from ui.common import (page, disclaimer, pipeline, bar, style, download,
                       BLUE, DARK, GOOD, BAD, WARN, GREY)

page("Supplier Hotspots")
p = pipeline()
rows = p["rows"]

bysup = {}
for r in rows:
    k = r.get("supplier_key")
    if not k:
        continue
    d = bysup.setdefault(k, {"name": r["supplier_name"], "em": 0.0, "spend": 0.0,
                             "n": 0, "dq": 0.0, "primary": False, "cats": set()})
    d["em"] += r.get("calculated_emissions_kgco2e") or 0
    d["spend"] += r.get("spend_usd_2022") or 0
    d["n"] += 1
    d["dq"] += r["overall_data_quality"]
    d["cats"].add(r.get("mapped_category"))
    if r.get("data_type") == "primary":
        d["primary"] = True
for d in bysup.values():
    d["avg_dq"] = d["dq"] / d["n"]

st.markdown("Where the emissions are, and — more usefully — where they are **badly evidenced**.")

c1, c2 = st.columns(2)
with c1:
    st.subheader("Top suppliers by emissions")
    srt = sorted(bysup.values(), key=lambda d: -d["em"])[:12]
    st.plotly_chart(bar([d["name"][:28] for d in srt][::-1], [d["em"]/1000 for d in srt][::-1],
                        horizontal=True, height=430, xtitle="t CO₂e"), width="stretch")
with c2:
    st.subheader("Top suppliers by spend")
    srt2 = sorted(bysup.values(), key=lambda d: -d["spend"])[:12]
    st.plotly_chart(bar([d["name"][:28] for d in srt2][::-1],
                        [d["spend"]/1000 for d in srt2][::-1], colours=BLUE,
                        horizontal=True, height=430, xtitle="k USD 2022"), width="stretch")

st.subheader("Engagement-priority matrix")
st.caption("High emissions **and** poor data quality is the worst quadrant: a big number you "
           "cannot defend. Those suppliers get contacted first.")
vals = list(bysup.values())
med_em = sorted(d["em"] for d in vals)[len(vals)//2]
fig = go.Figure()
for d in vals:
    if d["em"] <= 0:
        continue
    hi_em = d["em"] > med_em
    poor = d["avg_dq"] > 2.6
    colour = BAD if (hi_em and poor) else (WARN if hi_em else (BLUE if poor else GOOD))
    fig.add_scatter(x=[d["avg_dq"]], y=[d["em"]/1000], mode="markers",
                    marker=dict(size=10+min(22, d["n"]), color=colour, opacity=0.8,
                                line=dict(width=1, color="white")),
                    name=d["name"], showlegend=False,
                    hovertemplate=f"<b>{d['name']}</b><br>{d['em']/1000:,.1f} t CO₂e<br>"
                                  f"DQ {d['avg_dq']:.2f}<br>{d['n']} rows<extra></extra>")
fig.add_vline(x=2.6, line_dash="dot", line_color=GREY)
fig.add_hline(y=med_em/1000, line_dash="dot", line_color=GREY)
st.plotly_chart(style(fig, 470, "average data-quality score (1 best → 5 worst)", "t CO₂e"),
                width="stretch")

st.subheader("Suppliers with high emissions and no primary data")
bad = sorted([d for d in vals if not d["primary"] and d["em"] > 0], key=lambda d: -d["em"])[:15]
df = pd.DataFrame([{"Supplier": d["name"], "Emissions (t)": f"{d['em']/1000:,.1f}",
                    "Spend (USD)": f"{d['spend']:,.0f}", "Rows": d["n"],
                    "Avg DQ": f"{d['avg_dq']:.2f}",
                    "Categories": len([c for c in d["cats"] if c])} for d in bad])
st.dataframe(df, hide_index=True, width="stretch")
download(df, "suppliers_without_primary_data.csv")
st.divider(); disclaimer()
