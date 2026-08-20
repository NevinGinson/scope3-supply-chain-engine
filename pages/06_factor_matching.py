import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, streamlit as st
from ui.common import page, disclaimer, pipeline, bar, download, GOOD, BLUE, WARN, BAD

page("Emission Factor Matching")
p = pipeline()
rows, ms = p["rows"], p["match_stats"]

st.markdown("Every row records **how** it was matched and with what confidence — because "
            "*'which factor did you use and why'* is the first question an auditor asks.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Supplier-specific factors", ms["supplier_specific"])
c2.metric("Keyword matched", ms["keyword"])
c3.metric("Category-only fallback", ms["category_only"], "confidence downgraded",
          delta_color="off")
c4.metric("Unmatched", ms["unmatched"])

st.subheader("Matching cascade")
steps = [("1. Supplier-specific factor", ms["supplier_specific"], GOOD),
         ("2. Category + keyword", ms["keyword"], BLUE),
         ("3. Category only (downgraded)", ms["category_only"], WARN),
         ("4. Proxy default for category", ms["proxy_default"], WARN),
         ("5. Unmatched → unresolved", ms["unmatched"], BAD)]
st.plotly_chart(bar([s[0] for s in steps][::-1], [s[1] for s in steps][::-1],
                    colours=[s[2] for s in steps][::-1], horizontal=True, height=330,
                    xtitle="rows", text=[str(s[1]) for s in steps][::-1]), width="stretch")

st.subheader("Mapping confidence")
byc = {}
for r in rows:
    k = r.get("mapping_confidence", "none")
    byc[k] = byc.get(k, 0) + 1
order = [c for c in ("high", "medium", "low", "none") if c in byc]
st.plotly_chart(bar(order, [byc[c] for c in order],
                    colours=[{"high": GOOD, "medium": BLUE, "low": WARN, "none": BAD}[c] for c in order],
                    height=300, ytitle="rows", text=[str(byc[c]) for c in order]), width="stretch")

st.error(f"**{ms['category_corrected']} category mismatches caught** — rows whose ledger code "
         f"disagrees with the crosswalk (e.g. a laptop booked as Cat 1 that is really Cat 2 "
         f"capital goods). Each is flagged in the audit trail and on the Double-Counting page.")

st.subheader("Factor coverage")
byf = {}
for r in rows:
    k = (r.get("factor_id"), r.get("factor_description"), r.get("factor_source"))
    d = byf.setdefault(k, {"n": 0, "em": 0.0})
    d["n"] += 1
    d["em"] += r.get("calculated_emissions_kgco2e") or 0
df = pd.DataFrame([{"Factor ID": k[0] or "(none)", "Description": k[1], "Source": k[2],
                    "Rows": v["n"], "Emissions (t)": f"{v['em']/1000:,.1f}"}
                   for k, v in sorted(byf.items(), key=lambda kv: -kv[1]["em"])])
st.dataframe(df, hide_index=True, width="stretch", height=420)
download(df, "factor_coverage.csv")

st.subheader("Unmatched / unresolved rows")
un = [r for r in rows if r["calculation_method"] == "unresolved"]
st.caption(f"{len(un)} rows could not be calculated. They are reported, never silently dropped.")
st.dataframe(pd.DataFrame([{"Transaction": r["transaction_id"], "Supplier": r["supplier_name"],
    "Category": r.get("mapped_category"), "Why": r["calculation_note"][:110]} for r in un[:60]]),
    hide_index=True, width="stretch", height=300)
st.divider(); disclaimer()
