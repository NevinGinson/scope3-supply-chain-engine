import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model.double_counting_engine import DoubleCountingEngine

def r(**kw):
    d = {"transaction_id": "T1", "invoice_id": "INV-1", "supplier_name": "X", "supplier_key": "x",
         "mapped_category": 1, "scope3_category": 1, "calculated_emissions_kgco2e": 100.0,
         "date": "2024-03-01", "notes": "", "spend_usd_2022": 1000.0}
    d.update(kw); return d

def test_duplicate_invoice_flagged():
    w = DoubleCountingEngine().run([r(), r(transaction_id="T2")])
    assert any(x["warning_type"] == "duplicate_invoice" for x in w)

def test_mixed_method_flagged():
    w = DoubleCountingEngine().run([r(supplier_reported_emissions_kgco2e=50.0, activity_value=10.0)])
    assert any(x["warning_type"] == "mixed_method" for x in w)

def test_category_mismatch_flagged():
    w = DoubleCountingEngine().run([r(scope3_category=1, mapped_category=2)])
    assert any(x["warning_type"] == "category_overlap" for x in w)

def test_cat4_cat9_confusion_flagged_specifically():
    w = DoubleCountingEngine().run([r(scope3_category=4, mapped_category=9)])
    assert any(x["warning_type"] == "cat4_cat9_confusion" for x in w)

def test_freight_in_goods_price_flagged():
    w = DoubleCountingEngine().run([r(notes="Freight already included in supplier goods factor - double counting risk")])
    assert any(x["warning_type"] == "freight_in_goods_price" for x in w)

def test_negative_line_flagged():
    w = DoubleCountingEngine().run([r(is_credit_note=True)])
    assert any(x["warning_type"] == "negative_line" for x in w)

def test_every_warning_has_severity_and_detail():
    w = DoubleCountingEngine().run([r(), r(transaction_id="T2"), r(is_credit_note=True)])
    assert all(x["severity"] in ("high", "medium", "low") and x["detail"] for x in w)
