import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import csv
import pandas as pd, streamlit as st
from ui.common import page, disclaimer, pipeline, download, ROOT
from config import SCOPE3_CATEGORIES

page("Sources & Methodology")

st.error("**Synthetic procurement dataset designed to reproduce realistic Scope 3 data-quality "
         "problems, processed using real open emission-factor sources.** The supplier ledger is "
         "synthetic and does not represent any real company. This is not an official corporate "
         "footprint and not an assured GHG inventory.")

t1, t2, t3, t4 = st.tabs(["Calculation hierarchy", "Emission factors",
                          "Scope 3 categories", "Docs"])

with t1:
    st.markdown("""
### Method hierarchy (GHG Protocol)

| Priority | Method | Condition | Formula |
|---|---|---|---|
| 1 | **Supplier-specific** | supplier reported emissions **and they pass validation** | reported value |
| 2 | **Activity-based** | physical quantity + unit + matching activity factor | quantity × factor |
| 3 | **Spend-based** | spend + currency + category mapping | (spend → USD 2022) × EPA factor |
| 4 | **Unresolved** | none of the above | none — counted and reported |

**Spend-based, in full:**
```
spend_usd_2022 = spend_raw × fx_rate(currency, year) × us_deflator(price_year → 2022)
emissions      = spend_usd_2022 × epa_factor(naics)
```
EPA factors are quoted at **purchaser price with margins**, so they apply to the invoiced amount.

### Primary vs secondary
**Primary** = supplier-reported emissions or a supplier-specific factor that passed validation.
**Secondary** = spend-based EEIO factors, industry-average activity factors, proxy mappings.

### Validation of "primary" data
A supplier-reported figure implying more than **20 kg CO₂e/USD** is rejected — EPA's most
intensive commodity (cement) is 3.92, so anything above that ceiling is a unit error, not data.
The row falls through to the next method and the rejection is written into the audit trail.
""")

with t2:
    st.markdown("""
**US EPA Supply Chain GHG Emission Factors v1.3** — 1,016 NAICS-6 commodities,
kg CO₂e per **2022 USD purchaser price**, AR5 GWP-100.
[Source file](https://pasteur.epa.gov/uploads/10.23719/1531143/SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv)

**UK DEFRA / DESNZ GHG Conversion Factors** — activity factors for freight, travel, waste and
fuel WTT. Open Government Licence v3.0.
[Source](https://www.gov.uk/government/collections/government-conversion-factors-for-company-reporting)

⚠️ Both are shipped here as **documented sample subsets**, every row flagged
`is_sample_subset = yes`, with replacement instructions in `docs/DATA_SOURCES.md`.
""")
    f = os.path.join(ROOT, "data", "factors")
    epa = list(csv.DictReader(open(os.path.join(f, "epa_supply_chain_factors.csv"), encoding="utf-8")))
    defra = list(csv.DictReader(open(os.path.join(f, "defra_activity_factors.csv"), encoding="utf-8")))
    st.subheader(f"EPA factors in use ({len(epa)})")
    edf = pd.DataFrame([{"NAICS": r["naics_code"], "Commodity": r["naics_title"],
                         "kg CO₂e/USD": r["factor_value"], "Year": r["currency_year"],
                         "Subset": r["is_sample_subset"]} for r in epa])
    st.dataframe(edf, hide_index=True, width="stretch", height=300)
    download(edf, "epa_factors_in_use.csv")
    st.subheader(f"DEFRA activity factors ({len(defra)})")
    ddf = pd.DataFrame([{"ID": r["factor_id"], "Activity": r["activity"], "Unit": r["unit"],
                         "Factor": r["factor_value"], "Default cat": r["default_scope3_category"]}
                        for r in defra])
    st.dataframe(ddf, hide_index=True, width="stretch", height=280)
    st.caption("Note the spread: a euro of **cement** carries 3.924 kg CO₂e; a euro of "
               "**consulting** carries 0.078. About 50× apart — which is the whole argument for "
               "category-level factor matching rather than one blended average.")

with t3:
    st.dataframe(pd.DataFrame([{"Category": f"Cat {k}", "Name": v}
                               for k, v in SCOPE3_CATEGORIES.items()]),
                 hide_index=True, width="stretch", height=560)

with t4:
    docs = os.path.join(ROOT, "docs")
    files = sorted(x for x in os.listdir(docs) if x.endswith(".md"))
    pick = st.selectbox("Document", files)
    st.markdown(open(os.path.join(docs, pick), encoding="utf-8").read())

st.divider(); disclaimer()
