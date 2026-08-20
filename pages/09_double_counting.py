import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, streamlit as st
from ui.common import (page, disclaimer, pipeline, bar, download,
                       SEVERITY_COLOUR, BAD, WARN, BLUE)

page("Double-Counting Warnings")
p = pipeline()
warnings, summary = p["warnings"], p["warning_summary"]

st.markdown("The failure mode that quietly inflates Scope 3 inventories. The engine **flags** "
            "these with enough context for a human to decide — it does not silently 'fix' them.")

hi = [w for w in warnings if w["severity"] == "high"]
at_risk = sum(w["emissions_at_risk_kgco2e"] or 0 for w in hi)
c1, c2, c3 = st.columns(3)
c1.metric("Warnings raised", f"{len(warnings):,}")
c2.metric("High severity", len(hi))
c3.metric("Emissions at risk (high severity)", f"{at_risk/1000:,.1f} t CO₂e")

st.subheader("Warnings by type")
srt = sorted(summary.items(), key=lambda kv: kv[1]["count"])
st.plotly_chart(bar([k.replace("_", " ") for k, _ in srt], [v["count"] for _, v in srt],
                    colours=[SEVERITY_COLOUR[v["severity"]] for _, v in srt],
                    horizontal=True, height=420, xtitle="warnings",
                    text=[str(v["count"]) for _, v in srt]), width="stretch")

EXPLAIN = {
 "duplicate_invoice": "The same invoice booked twice. Counting both double-counts the emissions.",
 "mixed_method": "Supplier-reported emissions AND activity/spend data on one row. Only one method may be counted.",
 "freight_in_goods_price": "Freight may already sit inside the supplier's goods price and also be invoiced separately (Cat 1 vs Cat 4 overlap).",
 "category_overlap": "Ledger category disagrees with the crosswalk — risks counting the same activity in two categories.",
 "cat4_cat9_confusion": "Upstream (Cat 4) vs downstream (Cat 9) transport confusion.",
 "cat3_scope12_overlap": "Cat 3 must cover ONLY upstream WTT/T&D. The energy itself belongs in Scope 1 or 2.",
 "negative_line": "Credit/refund line. Confirm the original is also in scope, or the credit understates the inventory.",
 "inconsistent_unit": "Quantity present but unit unrecognised — activity method unavailable.",
 "outlier_intensity": "Emissions intensity far above the 95th percentile. Likely a unit error or misreported supplier value.",
 "supplier_month_category_repeat": "Many lines for the same supplier/category/month — check these are distinct purchases.",
}

st.subheader("Detail by warning type")
types = sorted(summary, key=lambda k: -summary[k]["count"])
pick = st.selectbox("Warning type", types,
                    format_func=lambda t: f"{t.replace('_',' ')} ({summary[t]['count']}, "
                                          f"{summary[t]['severity']})")
st.info(EXPLAIN.get(pick, ""))
sel = [w for w in warnings if w["warning_type"] == pick]
df = pd.DataFrame([{"Transaction": w["transaction_id"], "Invoice": w["invoice_id"],
                    "Supplier": w["supplier_name"], "Cat": w["scope3_category"],
                    "Severity": w["severity"],
                    "Emissions at risk (kg)": f"{w['emissions_at_risk_kgco2e'] or 0:,.1f}",
                    "Detail": w["detail"]} for w in sel])
st.dataframe(df, hide_index=True, width="stretch", height=380)
download(df, f"warnings_{pick}.csv")

alldf = pd.DataFrame([{"Transaction": w["transaction_id"], "Type": w["warning_type"],
                       "Severity": w["severity"], "Supplier": w["supplier_name"],
                       "Detail": w["detail"]} for w in warnings])
download(alldf, "double_counting_warnings.csv", "Download ALL warnings (CSV)")
st.divider(); disclaimer()
