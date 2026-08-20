import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, streamlit as st, plotly.graph_objects as go
from ui.common import (page, disclaimer, pipeline, uncertainty, uncertainty_by, style, bar,
                       download, METHOD_COLOUR, DARK, BLUE, GREY, BAD)
from model.uncertainty_engine import BANDS
from config import SCOPE3_CATEGORIES

page("Uncertainty Analysis")
p = pipeline()
n = st.select_slider("Monte Carlo iterations", [1000, 2000, 4000, 8000], 4000)
u = uncertainty(n)

st.markdown("A single Scope 3 total is a claim the data cannot support. Uncertainty here is "
            "dominated by **method**, not arithmetic.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Point estimate", f"{u['point_estimate']/1e6:,.1f} kt")
c2.metric("Mean", f"{u['mean']/1e6:,.1f} kt")
c3.metric("90% CI", f"{u['p5']/1e6:,.0f} – {u['p95']/1e6:,.0f} kt")
c4.metric("Relative range", f"±{u['relative_range_pct']:.0f}%")

st.subheader("Relative standard deviation by method")
st.plotly_chart(bar(list(BANDS), [v*100 for v in BANDS.values()],
                    colours=[METHOD_COLOUR.get(k, GREY) for k in BANDS], height=320,
                    ytitle="relative SD (%)",
                    text=[f"{v*100:.0f}%" for v in BANDS.values()]), width="stretch")
st.caption("Supplier-specific data is tight; a spend-based line applies a US industry average "
           "to a European invoice, so two suppliers with identical spend get identical "
           "emissions — obviously wrong, and the reason the band is wide.")

st.subheader("Uncertainty by category")
bycat = uncertainty_by("mapped_category", 1000)
fig = go.Figure()
for d in bycat[:12]:
    fig.add_trace(go.Scatter(
        x=[d["p5"]/1000, d["p95"]/1000], y=[f"Cat {d['mapped_category']}"]*2,
        mode="lines", line=dict(color=BLUE, width=6), showlegend=False,
        hovertemplate=f"Cat {d['mapped_category']}: {d['p5']/1000:,.0f} – "
                      f"{d['p95']/1000:,.0f} t<extra></extra>"))
    fig.add_trace(go.Scatter(x=[d["point_estimate"]/1000], y=[f"Cat {d['mapped_category']}"],
                             mode="markers", marker=dict(color=DARK, size=10, symbol="diamond"),
                             showlegend=False, hoverinfo="skip"))
st.plotly_chart(style(fig, 430, "t CO₂e (90% CI, diamond = point estimate)"), width="stretch")

df = pd.DataFrame([{"Category": f"Cat {d['mapped_category']}",
                    "Description": SCOPE3_CATEGORIES.get(d["mapped_category"], "")[:40],
                    "Rows": d["n_rows"],
                    "Point (t)": f"{d['point_estimate']/1000:,.1f}",
                    "P5 (t)": f"{d['p5']/1000:,.1f}", "P95 (t)": f"{d['p95']/1000:,.1f}",
                    "Range %": f"{d['relative_range_pct']:.1f}"} for d in bycat])
st.dataframe(df, hide_index=True, width="stretch")
download(df, "uncertainty_by_category.csv")

st.subheader("Top uncertainty drivers")
st.caption("Ranked by **absolute** uncertainty (emissions × relative SD) — the rows where "
           "better data would change the answer most.")
drv = p["engines"]["unc"].drivers(p["rows"], 12)
st.dataframe(pd.DataFrame([{"Transaction": d["transaction_id"], "Supplier": d["supplier_name"],
    "Cat": d["scope3_category"], "Method": d["calculation_method"],
    "Emissions (t)": f"{d['emissions_kgco2e']/1000:,.1f}",
    "Rel. SD": f"{d['rsd']:.2f}",
    "Absolute uncertainty (t)": f"{d['absolute_uncertainty_kgco2e']/1000:,.1f}"} for d in drv]),
    hide_index=True, width="stretch")
st.divider(); disclaimer()
