import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model.data_quality_engine import DataQualityEngine, CRITERIA, WEIGHTS

def test_weights_sum_to_one():
    assert abs(sum(WEIGHTS.values()) - 1.0) < 1e-9

def test_all_criteria_scored_and_in_range():
    s = DataQualityEngine().score_row({"calculation_method": "spend_based", "factor_id": "EPA-331110",
        "data_source": "ERP export", "supplier_country": "DE", "year": 2024,
        "mapping_confidence": "high", "currency": "EUR"})
    for c in CRITERIA:
        assert 1 <= s[c] <= 5, c
    assert 1 <= s["overall_data_quality"] <= 5

def test_supplier_specific_scores_better_than_spend_based():
    e = DataQualityEngine()
    good = e.score_row({"calculation_method": "supplier_specific", "factor_id": "SUPPLIER-SPECIFIC",
        "data_source": "PCF from supplier", "supplier_country": "DE", "year": 2024,
        "mapping_confidence": "high", "currency": "EUR", "spend_amount": 1, "scope3_category": 1,
        "supplier_id": "S1"})
    poor = e.score_row({"calculation_method": "spend_based", "factor_id": "EPA-331110",
        "data_source": "Manual entry", "supplier_country": "DE", "year": 2021,
        "mapping_confidence": "low", "currency": "EUR"})
    assert good["overall_data_quality"] < poor["overall_data_quality"]

def test_duplicate_invoice_raises_double_counting_risk():
    e = DataQualityEngine()
    s = e.score_row({"calculation_method": "spend_based", "is_duplicate_invoice": True,
                     "factor_id": "EPA-331110", "mapping_confidence": "high"})
    assert s["double_counting_risk"] == 5

def test_epa_factor_on_eu_supplier_flagged_geographically():
    """EPA factors describe the US economy - applying them to EU suppliers is a real weakness."""
    s = DataQualityEngine().score_row({"calculation_method": "spend_based",
        "factor_id": "EPA-331110", "supplier_country": "DE", "mapping_confidence": "high"})
    assert s["geographical_relevance"] >= 4

def test_bands_assigned():
    s = DataQualityEngine().score_row({"calculation_method": "unresolved", "factor_id": "",
                                       "mapping_confidence": "none", "data_source": "Manual entry"})
    assert s["data_quality_band"] in ("High", "Medium", "Low")
