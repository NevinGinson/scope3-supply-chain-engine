import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model.calculation_engine import CalculationEngine

def base(**kw):
    d = {"mapped_category": 1, "spend_usd_2022": 1000.0, "factor_value": 0.787,
         "factor_basis": "spend", "factor_id": "EPA-331110", "activity_value": None,
         "activity_unit": None, "supplier_reported_emissions_kgco2e": None}
    d.update(kw); return d

def test_method_hierarchy_supplier_wins():
    r = CalculationEngine().calculate(base(supplier_reported_emissions_kgco2e=500.0))
    assert r["calculation_method"] == "supplier_specific" and r["method_priority"] == 1

def test_activity_beats_spend():
    r = CalculationEngine().calculate(base(mapped_category=4, activity_value=1000.0,
        activity_unit="tonne.km", factor_value=0.1071, factor_basis="activity"))
    assert r["calculation_method"] == "activity_based"
    assert abs(r["calculated_emissions_kgco2e"] - 107.1) < 1e-6

def test_spend_based_calculation():
    r = CalculationEngine().calculate(base())
    assert r["calculation_method"] == "spend_based"
    assert abs(r["calculated_emissions_kgco2e"] - 787.0) < 1e-6

def test_unresolved_when_nothing_usable():
    r = CalculationEngine().calculate(base(spend_usd_2022=None, factor_value=None))
    assert r["calculation_method"] == "unresolved"
    assert r["calculated_emissions_kgco2e"] is None
    assert "UNRESOLVED" in r["calculation_note"]

def test_implausible_supplier_value_is_rejected():
    """Primary data is not trusted blindly - a unit error must not become the answer."""
    e = CalculationEngine()
    r = e.calculate(base(supplier_reported_emissions_kgco2e=500000.0, spend_usd_2022=100.0))
    assert r["calculation_method"] != "supplier_specific"
    assert "REJECTED" in r["calculation_note"]
    assert e.stats["supplier_value_rejected"] == 1

def test_wrong_activity_unit_does_not_get_multiplied_by_spend():
    """
    A tonne.km factor cannot be applied to a dollar amount - that is dimensionally
    meaningless (kg CO2e/tonne.km x USD). When the activity unit is wrong for the category
    AND the matched factor is activity-based, the engine must mark the row UNRESOLVED rather
    than produce a number that looks plausible and is nonsense.
    """
    r = CalculationEngine().calculate(base(mapped_category=4, activity_value=5.0,
        activity_unit="room.night", factor_value=10.4, factor_basis="activity"))
    assert r["calculation_method"] == "unresolved"
    assert "not valid for Scope 3 cat 4" in r["calculation_note"]


def test_spend_fallback_works_when_factor_is_spend_based():
    """With a spend factor available, a failed activity match does fall back to spend."""
    r = CalculationEngine().calculate(base(mapped_category=4, activity_value=5.0,
        activity_unit="room.night", factor_value=0.595, factor_basis="spend"))
    assert r["calculation_method"] == "spend_based"

def test_every_calculated_row_has_a_note():
    e = CalculationEngine()
    for r in (base(), base(supplier_reported_emissions_kgco2e=10.0), base(spend_usd_2022=None, factor_value=None)):
        assert e.calculate(r)["calculation_note"]
