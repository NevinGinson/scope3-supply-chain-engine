import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model.primary_secondary_engine import PrimarySecondaryEngine

def test_supplier_specific_is_primary():
    r = PrimarySecondaryEngine().classify({"calculation_method": "supplier_specific"})
    assert r["data_type"] == "primary"

def test_spend_based_is_secondary():
    r = PrimarySecondaryEngine().classify({"calculation_method": "spend_based",
                                           "mapping_confidence": "high"})
    assert r["data_type"] == "secondary"

def test_activity_based_is_secondary():
    r = PrimarySecondaryEngine().classify({"calculation_method": "activity_based"})
    assert r["data_type"] == "secondary"

def test_unresolved_is_its_own_class():
    r = PrimarySecondaryEngine().classify({"calculation_method": "unresolved"})
    assert r["data_type"] == "unresolved"

def test_every_classification_has_a_reason():
    e = PrimarySecondaryEngine()
    for m in ("supplier_specific", "activity_based", "spend_based", "unresolved"):
        assert e.classify({"calculation_method": m, "mapping_confidence": "low"})["data_type_reason"]

def test_coverage_percentages_add_up():
    e = PrimarySecondaryEngine()
    rows = [{"calculation_method": "supplier_specific", "calculated_emissions_kgco2e": 100.0,
             "spend_usd_2022": 50.0, "supplier_key": "a", "mapped_category": 1},
            {"calculation_method": "spend_based", "calculated_emissions_kgco2e": 300.0,
             "spend_usd_2022": 150.0, "supplier_key": "b", "mapped_category": 1,
             "mapping_confidence": "high"}]
    rows = e.run(rows)
    c = e.coverage(rows)
    assert abs(c["primary_emissions_pct"] - 25.0) < 1e-6
    assert abs(c["primary_emissions_pct"] + c["secondary_emissions_pct"] - 100.0) < 1e-6
