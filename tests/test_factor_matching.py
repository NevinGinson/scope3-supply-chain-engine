import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model.factor_matching_engine import FactorMatchingEngine
F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "factors")

def test_keyword_match_finds_cement():
    e = FactorMatchingEngine(F)
    m = e.match({"purchase_description": "Zement bulk delivery", "internal_category": "RAW_MINERAL",
                 "scope3_category": 1})
    assert m["factor_id"] == "EPA-327310"
    assert abs(m["factor_value"] - 3.924) < 1e-9      # real EPA v1.3 value

def test_laptop_maps_to_capital_goods_not_cat1():
    e = FactorMatchingEngine(F)
    m = e.match({"purchase_description": "Laptop notebook fleet purchase",
                 "internal_category": "CAPEX_IT", "scope3_category": 2})
    assert m["mapped_category"] == 2

def test_category_mismatch_is_flagged():
    e = FactorMatchingEngine(F)
    m = e.match({"purchase_description": "Laptop notebook fleet purchase",
                 "internal_category": "CAPEX_IT", "scope3_category": 1})
    assert "CATEGORY MISMATCH" in m["mapping_note"]

def test_supplier_specific_factor_wins():
    e = FactorMatchingEngine(F)
    m = e.match({"purchase_description": "Steel coil", "internal_category": "RAW_METALS",
                 "scope3_category": 1, "supplier_reported_emission_factor": 0.42})
    assert m["factor_id"] == "SUPPLIER-SPECIFIC" and m["factor_value"] == 0.42

def test_unknown_category_falls_back_to_proxy_with_low_confidence():
    e = FactorMatchingEngine(F)
    m = e.match({"purchase_description": "something unusual", "internal_category": "NOT_A_CATEGORY",
                 "scope3_category": 5})
    assert m["mapping_confidence"] == "low"
    assert "PROXY" in m["mapping_note"]

def test_every_matched_row_has_a_source():
    e = FactorMatchingEngine(F)
    m = e.match({"purchase_description": "Sea freight container", "internal_category": "FREIGHT_IN",
                 "scope3_category": 4})
    assert m["factor_source"] and m["factor_source_url"].startswith("http")
