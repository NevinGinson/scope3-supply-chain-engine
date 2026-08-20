import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model.currency_engine import CurrencyEngine
F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "factors")

def test_usd_2022_is_identity():
    e = CurrencyEngine(F)
    v, _, _, _, _ = e.convert(1000.0, "USD", 2022)
    assert abs(v - 1000.0) < 1e-9

def test_eur_converts_and_deflates():
    e = CurrencyEngine(F)
    v, note, _, _, _ = e.convert(1000.0, "EUR", 2024)
    assert abs(v - 1000 * 1.0820 * 0.9370) < 1e-6
    assert "deflator" in note

def test_missing_currency_is_assumed_and_flagged():
    e = CurrencyEngine(F)
    v, _, assumptions, _, _ = e.convert(100.0, "", 2023)
    assert v is not None and any("assumed" in a for a in assumptions)

def test_no_spend_returns_none():
    e = CurrencyEngine(F)
    v, _, _, _, _ = e.convert(None, "EUR", 2024)
    assert v is None

def test_negative_spend_stays_negative():
    e = CurrencyEngine(F)
    v, _, _, _, _ = e.convert(-500.0, "EUR", 2023)
    assert v < 0


def test_assumed_currency_is_written_back_to_the_row():
    """
    Regression: a row with a missing currency was converted (correctly, assuming EUR) but the
    currency field stayed blank in the export. An auditor reading the CSV then sees a USD
    figure with no stated source currency. The assumption must be visible AND recorded.
    """
    e = CurrencyEngine(F)
    rows = [{"spend_amount": 1000.0, "currency": "", "price_year": 2023, "year": 2023}]
    rows = e.run(rows)
    assert rows[0]["currency"] == "EUR"
    assert rows[0]["currency_assumed"] is True
    assert "assumed" in rows[0]["cleaning_notes"]


def test_real_currency_is_not_flagged_as_assumed():
    e = CurrencyEngine(F)
    rows = [{"spend_amount": 1000.0, "currency": "GBP", "price_year": 2023, "year": 2023}]
    rows = e.run(rows)
    assert rows[0]["currency"] == "GBP" and rows[0]["currency_assumed"] is False
