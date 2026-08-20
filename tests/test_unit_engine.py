import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model.unit_engine import UnitEngine

def test_mass_spellings_collapse_to_tonne():
    e = UnitEngine()
    for s in ["t", "to", "tonne", "tonnes", "T"]:
        v, u, _ = e.convert(5.0, s)
        assert u == "tonne" and abs(v - 5.0) < 1e-9, s

def test_kg_converts_to_tonne():
    e = UnitEngine()
    v, u, _ = e.convert(2500.0, "KG")
    assert u == "tonne" and abs(v - 2.5) < 1e-9

def test_tonne_km_spellings():
    e = UnitEngine()
    for s in ["tonne.km", "tkm", "t-km"]:
        _, u, _ = e.convert(100.0, s)
        assert u == "tonne.km", s

def test_unrecognised_unit_is_unresolved_not_guessed():
    e = UnitEngine()
    v, u, note = e.convert(10.0, "widgets")
    assert v is None and u is None and "not recognised" in note

def test_derive_tonne_km_from_mass_and_distance():
    e = UnitEngine()
    tkm, note = e.derive_tonne_km(12.0, "t", 600.0, "km")
    assert abs(tkm - 7200.0) < 1e-6

def test_derive_tonne_km_handles_kg():
    e = UnitEngine()
    tkm, _ = e.derive_tonne_km(2000.0, "kg", 100.0, "km")
    assert abs(tkm - 200.0) < 1e-6
