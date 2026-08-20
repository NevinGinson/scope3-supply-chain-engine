"""
Shared UI layer for the Scope 3 dashboard.

The whole pipeline runs ONCE per session (cached) and every page reads the same result, so the
numbers can never disagree between pages. Charts use a plain analytical style: white background,
muted blue, light grey grid, no gradients.
"""
from __future__ import annotations

import csv
import os
import sys
from typing import Any, Dict, List

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from config import SCOPE3_CATEGORIES, DISCLAIMER            # noqa: E402
from model.cleaning_engine import CleaningEngine            # noqa: E402
from model.currency_engine import CurrencyEngine            # noqa: E402
from model.unit_engine import UnitEngine                    # noqa: E402
from model.factor_matching_engine import FactorMatchingEngine  # noqa: E402
from model.calculation_engine import CalculationEngine      # noqa: E402
from model.primary_secondary_engine import PrimarySecondaryEngine  # noqa: E402
from model.data_quality_engine import DataQualityEngine, CRITERIA  # noqa: E402
from model.double_counting_engine import DoubleCountingEngine  # noqa: E402
from model.uncertainty_engine import UncertaintyEngine      # noqa: E402
from model.improvement_engine import ImprovementEngine      # noqa: E402

# ----------------------------------------------------------------- palette
BLUE = "#4C6E91"
DARK = "#2F4A66"
LIGHT = "#A9BED2"
PALE = "#DCE5ED"
GOOD = "#5C8A72"
WARN = "#B08968"
BAD = "#B4656F"
GREY = "#8A8A8A"
GRID = "#E6E6E6"
INK = "#333333"

METHOD_COLOUR = {"supplier_specific": GOOD, "activity_based": BLUE,
                 "spend_based": LIGHT, "unresolved": BAD}
DQ_COLOUR = {"High": GOOD, "Medium": BLUE, "Low": BAD}
SEVERITY_COLOUR = {"high": BAD, "medium": WARN, "low": LIGHT}


def page(title: str) -> None:
    st.set_page_config(page_title=f"Scope 3 Engine — {title}", page_icon="📊", layout="wide")
    st.markdown(
        f"<style>.block-container{{max-width:1280px;padding-top:2rem}}"
        f"h1,h2,h3{{color:{DARK}}}[data-testid='stMetricValue']{{color:{DARK}}}</style>",
        unsafe_allow_html=True)
    st.title(title)


def disclaimer() -> None:
    st.caption(DISCLAIMER + "  Emission factors: **US EPA Supply Chain GHG Factors v1.3** and "
                            "**UK DEFRA/DESNZ** conversion factors (real open data, sample subsets).")


# ----------------------------------------------------------- the pipeline (cached)
@st.cache_resource(show_spinner="Running the Scope 3 pipeline…")
def pipeline() -> Dict[str, Any]:
    raw_path = os.path.join(ROOT, "data", "raw", "supplier_transactions_messy.csv")
    fact = os.path.join(ROOT, "data", "factors")
    with open(raw_path, newline="", encoding="utf-8") as f:
        raw = list(csv.DictReader(f))

    ce = CleaningEngine(raw)
    rows = ce.run()
    cu = CurrencyEngine(fact)
    rows = cu.run(rows)
    ue = UnitEngine()
    rows = ue.run(rows)
    fm = FactorMatchingEngine(fact)
    rows = fm.run(rows)
    calc = CalculationEngine()
    rows = calc.run(rows)
    ps = PrimarySecondaryEngine()
    rows = ps.run(rows)
    dq = DataQualityEngine()
    rows = dq.run(rows)
    dc = DoubleCountingEngine()
    warnings = dc.run(rows)
    unc = UncertaintyEngine()
    ie = ImprovementEngine()
    improvements = ie.run(rows, warnings)

    return {
        "raw": raw, "rows": rows, "warnings": warnings, "improvements": improvements,
        "cleaning_stats": ce.stats, "cleaning_variants": ce.variant_examples(10),
        "currency_stats": cu.stats, "unit_stats": ue.stats, "match_stats": fm.stats,
        "calc_stats": calc.stats, "coverage": ps.coverage(rows),
        "warning_summary": dc.summary(warnings),
        "improvement_summary": ie.summary(improvements),
        "engines": {"dq": dq, "unc": unc, "ie": ie},
    }


@st.cache_data(show_spinner="Sampling uncertainty…")
def uncertainty(n: int = 4000):
    p = pipeline()
    return p["engines"]["unc"].run(p["rows"], n)


@st.cache_data(show_spinner="Sampling by group…")
def uncertainty_by(key: str, n: int = 1200):
    p = pipeline()
    return p["engines"]["unc"].by_group(p["rows"], key, n)


def total_emissions(rows: List[Dict]) -> float:
    return sum(r.get("calculated_emissions_kgco2e") or 0.0 for r in rows)


def cat_label(c) -> str:
    try:
        return f"Cat {int(c)} — {SCOPE3_CATEGORIES[int(c)]}"
    except (TypeError, ValueError, KeyError):
        return "unmapped"


# ----------------------------------------------------------------- charts
def style(fig, height=420, xtitle="", ytitle=""):
    fig.update_layout(template="simple_white", height=height,
                      margin=dict(l=10, r=10, t=40, b=10), plot_bgcolor="white",
                      paper_bgcolor="white",
                      font=dict(family="Helvetica, Arial, sans-serif", size=13, color=INK),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_xaxes(showgrid=False, linecolor=GRID, ticks="outside", tickcolor=GRID,
                     title_text=xtitle)
    fig.update_yaxes(showgrid=True, gridcolor=GRID, linecolor=GRID, ticks="outside",
                     tickcolor=GRID, title_text=ytitle, zeroline=False)
    return fig


def bar(labels, values, colours=None, height=420, xtitle="", ytitle="", horizontal=False,
        text=None):
    fig = go.Figure()
    if horizontal:
        fig.add_bar(y=labels, x=values, orientation="h",
                    marker_color=colours or BLUE, text=text, textposition="outside")
    else:
        fig.add_bar(x=labels, y=values, marker_color=colours or BLUE, text=text,
                    textposition="outside")
    return style(fig, height, xtitle, ytitle)


# ----------------------------------------------------------------- filters
def sidebar_filters(rows: List[Dict], prefix="f") -> Dict[str, Any]:
    with st.sidebar:
        st.markdown("### Filters")
        cats = sorted({r.get("mapped_category") for r in rows if r.get("mapped_category")})
        chosen_cats = st.multiselect("Scope 3 category", cats, default=cats,
                                     format_func=lambda c: f"Cat {c}", key=f"{prefix}_c")
        methods = ["supplier_specific", "activity_based", "spend_based", "unresolved"]
        chosen_m = st.multiselect("Calculation method", methods, default=methods, key=f"{prefix}_m")
        dtypes = ["primary", "secondary", "unresolved"]
        chosen_d = st.multiselect("Data type", dtypes, default=dtypes, key=f"{prefix}_d")
        bus = sorted({r.get("business_unit") for r in rows if r.get("business_unit")})
        chosen_bu = st.multiselect("Business unit", bus, default=bus, key=f"{prefix}_bu")
        st.markdown("---")
        st.caption("Filters apply to the tables and charts on this page.")
    return {"cats": chosen_cats, "methods": chosen_m, "dtypes": chosen_d, "bus": chosen_bu}


def apply_filters(rows: List[Dict], f: Dict[str, Any]) -> List[Dict]:
    return [r for r in rows
            if r.get("mapped_category") in f["cats"]
            and r.get("calculation_method") in f["methods"]
            and r.get("data_type") in f["dtypes"]
            and r.get("business_unit") in f["bus"]]


def download(df: pd.DataFrame, name: str, label="Download this table (CSV)"):
    st.download_button(label, df.to_csv(index=False), name, "text/csv")


def as_text(v, fmt="{:,.1f}"):
    """Format for display. Every table column must be one dtype, or arrow rendering fails."""
    return "" if v is None else fmt.format(v)
