import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, streamlit as st
from ui.common import (page, disclaimer, pipeline, bar, download, sidebar_filters,
                       apply_filters, DQ_COLOUR, GOOD, BLUE, BAD)
from model.data_quality_engine import CRITERIA, WEIGHTS

page("Data Quality & Audit Trail")
p = pipeline()
f = sidebar_filters(p["rows"], "dq")
rows = apply_filters(p["rows"], f)
dq = p["engines"]["dq"]

if not rows:
    st.warning("No rows match the filters.")
    st.stop()

avg = sum(r["overall_data_quality"] for r in rows) / len(rows)
c1, c2, c3 = st.columns(3)
c1.metric("Rows in view", f"{len(rows):,}")
c2.metric("Average score", f"{avg:.2f} / 5", "1 = best", delta_color="off")
bands = {}
for r in rows:
    bands[r["data_quality_band"]] = bands.get(r["data_quality_band"], 0) + 1
c3.metric("Low-quality rows", bands.get("Low", 0))

st.subheader("The nine criteria")
st.caption("Each scored 1 (best) to 5 (worst) and weighted. Modelled on the pedigree approach "
           "used in LCA data quality assessment, adapted to Scope 3.")
means = {c: sum(r[c] for r in rows)/len(rows) for c in CRITERIA}
srt = sorted(means.items(), key=lambda kv: kv[1])
st.plotly_chart(bar([f"{k}  (w={WEIGHTS[k]:.2f})" for k, _ in srt][::-1],
                    [v for _, v in srt][::-1], horizontal=True, height=380,
                    xtitle="mean score (1 best → 5 worst)",
                    text=[f"{v:.2f}" for _, v in srt][::-1]), width="stretch")

c1, c2 = st.columns(2)
with c1:
    st.subheader("By calculation method")
    agg = dq.aggregate(rows, "calculation_method")
    st.dataframe(pd.DataFrame([{"Method": k, "Rows": v["rows"],
                                "Avg DQ": f"{v['avg_data_quality']:.2f}",
                                "Emissions (t)": f"{v['emissions']/1000:,.1f}"}
                               for k, v in sorted(agg.items(), key=lambda kv: kv[1]["avg_data_quality"])]),
                 hide_index=True, width="stretch")
with c2:
    st.subheader("By business unit")
    agg2 = dq.aggregate(rows, "business_unit")
    st.dataframe(pd.DataFrame([{"Business unit": k, "Rows": v["rows"],
                                "Avg DQ": f"{v['avg_data_quality']:.2f}",
                                "Emissions (t)": f"{v['emissions']/1000:,.1f}"}
                               for k, v in sorted(agg2.items(), key=lambda kv: kv[1]["avg_data_quality"])]),
                 hide_index=True, width="stretch")

st.subheader("Row-level audit trail")
st.caption("Every row carries the method chosen, why, the factor used, its source, and the "
           "calculation as executed. This is what an auditor follows.")
q = st.text_input("Search transaction / supplier", "")
sel = [r for r in rows if not q or q.lower() in r["transaction_id"].lower()
       or q.lower() in (r["supplier_name"] or "").lower()]
df = pd.DataFrame([{
    "Transaction": r["transaction_id"], "Supplier": r["supplier_name"],
    "Cat": r.get("mapped_category"), "Method": r["calculation_method"],
    "Data type": r.get("data_type"), "Factor": r.get("factor_id", ""),
    "Source": r.get("factor_source", "")[:34],
    "Emissions (kg)": f"{r.get('calculated_emissions_kgco2e') or 0:,.1f}",
    "DQ": f"{r['overall_data_quality']:.2f}", "Band": r["data_quality_band"],
    "Calculation note": r["calculation_note"][:120]} for r in sel[:400]])
st.dataframe(df, hide_index=True, width="stretch", height=430)
download(df, "audit_trail.csv")
st.divider(); disclaimer()
