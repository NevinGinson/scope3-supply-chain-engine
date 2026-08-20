import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, streamlit as st
from ui.common import page, disclaimer, pipeline, bar, download, GOOD, BAD, BLUE

page("Data Ingestion & Cleaning")
p = pipeline()
cs, cu, un, fm = p["cleaning_stats"], p["currency_stats"], p["unit_stats"], p["match_stats"]

st.markdown("The least glamorous stage, and the one that decides whether everything downstream "
            "is trustworthy. If supplier-name variants survive, the hotspot ranking is wrong.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Raw rows in", f"{cs['rows_in']:,}")
c2.metric("Rows out", f"{cs['rows_out']:,}", "nothing dropped", delta_color="off")
c3.metric("Raw supplier strings", cs["raw_supplier_strings"])
c4.metric("Real suppliers after cleaning", cs["unique_suppliers_after_cleaning"],
          f"-{cs['raw_supplier_strings']-cs['unique_suppliers_after_cleaning']} merged",
          delta_color="inverse")

st.subheader("What the cleaner found")
issues = [("Suppliers with merged name variants", cs["suppliers_with_merged_variants"]),
          ("Duplicate invoice rows", cs["duplicate_invoice_rows"]),
          ("Missing spend", cs["missing_spend"]),
          ("Missing currency", cs["missing_currency"]),
          ("Missing Scope 3 category", cs["missing_category"]),
          ("Credit / refund lines", cs["credit_notes"]),
          ("Unparseable dates", cs["unparseable_dates"])]
st.plotly_chart(bar([k for k, _ in issues][::-1], [v for _, v in issues][::-1],
                    horizontal=True, height=340, xtitle="rows affected",
                    text=[str(v) for _, v in issues][::-1]), width="stretch")

st.subheader("Supplier-name merges (auditable)")
st.caption("No fuzzy matching. Normalisation is deterministic — strip accents, collapse "
           "abbreviations, strip legal forms — so a reviewer can see exactly why rows merged.")
st.dataframe(pd.DataFrame([{"Canonical supplier": n, "Merged from": " · ".join(v)}
                           for n, v in p["cleaning_variants"]]),
             hide_index=True, width="stretch")

c1, c2, c3 = st.columns(3)
with c1:
    st.subheader("Currency")
    st.metric("Converted to USD 2022", f"{cu['converted']:,}")
    st.metric("Currency assumed & flagged", cu["currency_assumed"])
    st.caption("EPA factors are **2022-USD** denominated, so spend is FX-converted **and** "
               "CPI-deflated. Skipping deflation biases the total upward.")
with c2:
    st.subheader("Units")
    st.metric("Activity rows resolved", un["resolved"])
    st.metric("tonne.km derived from mass × distance", un["derived_tonne_km"])
    st.metric("Unit missing / unusable", un["missing_unit"] + un["unresolved"])
    st.caption("Unrecognised units are marked unresolved, never guessed.")
with c3:
    st.subheader("Factor matching")
    st.metric("Supplier-specific factors", fm["supplier_specific"])
    st.metric("Keyword matched", fm["keyword"])
    st.metric("Category-only fallback", fm["category_only"])
    st.metric("Category mismatches caught", fm["category_corrected"],
              "ledger vs crosswalk", delta_color="off")

st.divider()
st.subheader("Before / after, row level")
sample = p["rows"][:200]
df = pd.DataFrame([{"Transaction": r["transaction_id"], "Raw supplier": r["supplier_raw"],
                    "Cleaned supplier": r["supplier_name"],
                    "Raw date": "", "Cleaned date": r["date"],
                    "Currency": r["currency"], "Spend USD2022":
                    f"{r['spend_usd_2022']:,.2f}" if r.get("spend_usd_2022") else "",
                    "Unit note": r.get("unit_note", "")} for r in sample])
raws = {x["transaction_id"]: x["date_raw"] for x in p["raw"]}
df["Raw date"] = [raws.get(t, "") for t in df["Transaction"]]
st.dataframe(df, hide_index=True, width="stretch", height=380)
download(df, "cleaning_before_after.csv")
st.divider(); disclaimer()
