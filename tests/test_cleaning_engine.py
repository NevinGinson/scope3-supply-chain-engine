import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model.cleaning_engine import (normalise_supplier, clean_date, clean_number,
                                   clean_category, clean_country)

def test_supplier_variants_collapse():
    v = ["Stahlwerk Nord GmbH", "STAHLWERK NORD GMBH", "Stahlwerk Nord Gmbh.",
         "Stahlwerk  Nord GmbH", "Stahlwerk Nord"]
    assert len({normalise_supplier(x) for x in v}) == 1

def test_umlauts_and_legal_forms():
    assert normalise_supplier("Gießerei Ostwald GmbH") == normalise_supplier("GIESSEREI OSTWALD")
    assert normalise_supplier("Kupferwerke Süd") == normalise_supplier("KUPFERWERKE SUED GmbH")
    assert normalise_supplier("Polychem Benelux B.V.") == normalise_supplier("POLYCHEM BENELUX")

def test_different_suppliers_stay_separate():
    assert normalise_supplier("Stahlwerk Nord") != normalise_supplier("Stahlwerk Sued")

def test_all_four_date_formats():
    for s in ["2024-03-11", "11.03.2024", "03/11/2024", "11-Mar-2024"]:
        iso, yr = clean_date(s)
        assert iso == "2024-03-11" and yr == 2024, s

def test_number_parsing():
    assert clean_number("1,234.56") == 1234.56
    assert clean_number("-500.00") == -500.0
    assert clean_number("") is None
    assert clean_number("abc") is None

def test_category_parsing():
    assert clean_category("Category 4") == 4
    assert clean_category("4") == 4
    assert clean_category("") is None
    assert clean_category("99") is None

def test_country_normalisation():
    assert clean_country("Deutschland") == "DE"
    assert clean_country("Germany") == "DE"
    assert clean_country("de") == "DE"
