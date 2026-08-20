"""Central configuration for the Scope 3 engine."""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
RAW = os.path.join(DATA, "raw")
FACTORS = os.path.join(DATA, "factors")
PROCESSED = os.path.join(DATA, "processed")

EPA_BASE_CURRENCY_YEAR = 2022      # EPA v1.3 factors are kg CO2e per 2022 USD
EPA_BASE_CURRENCY = "USD"

SCOPE3_CATEGORIES = {
    1: "Purchased goods and services",
    2: "Capital goods",
    3: "Fuel- and energy-related activities (not in Scope 1 or 2)",
    4: "Upstream transportation and distribution",
    5: "Waste generated in operations",
    6: "Business travel",
    7: "Employee commuting",
    8: "Upstream leased assets",
    9: "Downstream transportation and distribution",
    10: "Processing of sold products",
    11: "Use of sold products",
    12: "End-of-life treatment of sold products",
    13: "Downstream leased assets",
    14: "Franchises",
    15: "Investments",
}

METHOD_PRIORITY = {"supplier_specific": 1, "activity_based": 2, "spend_based": 3, "unresolved": 4}

# uncertainty multipliers by method (used in Phase 4)
UNCERTAINTY = {
    "supplier_specific": 0.15,
    "activity_based": 0.30,
    "spend_based": 0.60,
    "proxy": 0.90,
}

DISCLAIMER = ("Synthetic procurement dataset designed to reproduce realistic Scope 3 "
              "data-quality problems, processed using real open emission-factor sources. "
              "Not an official corporate footprint.")
