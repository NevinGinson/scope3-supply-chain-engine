import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, streamlit as st
from ui.common import (page, disclaimer, pipeline, bar, download, cat_label,
                       METHOD_COLOUR, GREY)
from config import SCOPE3_CATEGORIES

page("Category Explorer")
p = pipeline()
rows = p["rows"]
cats = sorted({r.get("mapped_category") for r in rows if r.get("mapped_category")})
c = st.selectbox("Scope 3 category", cats, format_func=cat_label)
sel = [r for r in rows if r.get("mapped_category") == c]
em = sum(r.get("calculated_emissions_kgco2e") or 0 for r in sel)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Emissions", f"{em/1000:,.1f} t CO₂e")
c2.metric("Transactions", len(sel))
c3.metric("Suppliers", len({r["supplier_key"] for r in sel if r["supplier_key"]}))
c4.metric("Avg data quality", f"{sum(r['overall_data_quality'] for r in sel)/len(sel):.2f}"
          if sel else "—")

st.subheader("Suppliers in this category")
bysup = {}
for r in sel:
    k = r.get("supplier_name") or "(unknown)"
    d = bysup.setdefault(k, {"em": 0.0, "n": 0, "dq": 0.0, "primary": False})
    d["em"] += r.get("calculated_emissions_kgco2e") or 0
    d["n"] += 1
    d["dq"] += r["overall_data_quality"]
    if r.get("data_type") == "primary":
        d["primary"] = True
srt = sorted(bysup.items(), key=lambda kv: -kv[1]["em"])[:15]
st.plotly_chart(bar([k for k, _ in srt][::-1], [v["em"]/1000 for _, v in srt][::-1],
                    horizontal=True, height=40*len(srt)+120, xtitle="t CO₂e"), width="stretch")

st.subheader("Factors used")
byf = {}
for r in sel:
    k = (r.get("factor_id"), r.get("factor_description"), r.get("factor_source"))
    byf[k] = byf.get(k, 0) + 1
st.dataframe(pd.DataFrame([{"Factor ID": k[0], "Description": k[1], "Source": k[2], "Rows": v}
                           for k, v in sorted(byf.items(), key=lambda kv: -kv[1])]),
             hide_index=True, width="stretch")

st.subheader("Transactions")
df = pd.DataFrame([{
    "Transaction": r["transaction_id"], "Supplier": r["supplier_name"],
    "Method": r["calculation_method"], "Data type": r.get("data_type"),
    "Emissions (kg)": f"{r.get('calculated_emissions_kgco2e') or 0:,.1f}",
    "DQ": f"{r['overall_data_quality']:.2f}", "Band": r["data_quality_band"],
    "Factor": r.get("factor_id", "")} for r in sel])
st.dataframe(df, hide_index=True, width="stretch", height=400)
download(df, f"category_{c}_transactions.csv")

imp = [d for d in p["improvements"] if d["scope3_category"] == c][:6]
if imp:
    st.subheader("Improvement actions for this category")
    st.dataframe(pd.DataFrame([{"Rank": d["priority_rank"], "Supplier": d["supplier_name"],
        "Removable uncertainty (t)": f"{d['uncertainty_removable_kgco2e']/1000:,.1f}",
        "Action": d["recommended_actions"]} for d in imp]), hide_index=True, width="stretch")
st.divider(); disclaimer()
