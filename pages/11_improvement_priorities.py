import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, streamlit as st
from ui.common import page, disclaimer, pipeline, bar, download, GOOD, BLUE, BAD, DARK
from config import SCOPE3_CATEGORIES

page("Improvement Priorities")
p = pipeline()
table, s = p["improvements"], p["improvement_summary"]

st.markdown("Ranked by **uncertainty removable**, not emissions. A large but well-evidenced "
            "supplier is not the priority; a large supplier sitting on a spend-based proxy is.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Supplier × category groups", s["groups"])
c2.metric("Total uncertainty", f"{s['total_uncertainty_kgco2e']/1e6:,.1f} kt")
c3.metric("Removable", f"{s['removable_total_kgco2e']/1e6:,.1f} kt")
c4.metric("Groups with no primary data", s["groups_without_primary"])

st.success(f"**The top 20 groups hold {s['top20_share_of_removable_pct']:.1f}% of all removable "
           f"uncertainty.** That is the argument for targeted supplier engagement rather than "
           f"emailing every supplier.")

top_n = st.slider("Show top N groups", 5, 40, 15)
top = table[:top_n]
st.plotly_chart(bar([f"{d['supplier_name'][:24]} · Cat {d['scope3_category']}" for d in top][::-1],
                    [d["uncertainty_removable_kgco2e"]/1000 for d in top][::-1],
                    horizontal=True, height=32*top_n+130,
                    xtitle="removable uncertainty (t CO₂e)"), width="stretch")

st.subheader("Priority table")
df = pd.DataFrame([{
    "Rank": d["priority_rank"], "Supplier": d["supplier_name"],
    "Cat": d["scope3_category"], "Rows": d["n_rows"],
    "Emissions (t)": f"{d['emissions_kgco2e']/1000:,.1f}",
    "Spend (USD)": f"{d['spend_usd_2022']:,.0f}",
    "Intensity (kg/USD)": f"{d['emissions_intensity_kgco2e_per_usd']:.3f}"
                          if d["emissions_intensity_kgco2e_per_usd"] else "—",
    "Avg DQ": f"{d['avg_data_quality']:.2f}",
    "Primary data": "yes" if d["has_primary_data"] else "no",
    "Method": d["dominant_method"],
    "Removable (t)": f"{d['uncertainty_removable_kgco2e']/1000:,.1f}",
    "Recommended actions": d["recommended_actions"]} for d in table])
st.dataframe(df, hide_index=True, width="stretch", height=440)
download(df, "improvement_priority_table.csv")

st.subheader("What the actions actually are")
acts = {}
for d in table:
    for a in d["recommended_actions"].split(" | "):
        acts[a] = acts.get(a, 0) + 1
srt = sorted(acts.items(), key=lambda kv: kv[1])
st.plotly_chart(bar([k[:62] for k, _ in srt], [v for _, v in srt], horizontal=True,
                    height=42*len(srt)+120, xtitle="groups",
                    text=[str(v) for _, v in srt]), width="stretch")
st.divider(); disclaimer()
