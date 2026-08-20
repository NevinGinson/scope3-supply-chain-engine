"""
Regression tests for a bug the improvement engine surfaced: one supplier appearing as several
entries in the engagement list.

Two causes, both real: "A.G." was tokenised as "a g" and never matched the legal-form list, and
"Aluminium"/"Aluminum" is a genuine EN-GB/EN-US variant in supplier master data.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model.cleaning_engine import normalise_supplier
from model.improvement_engine import ImprovementEngine


def test_dotted_legal_form_is_stripped():
    assert normalise_supplier("Aluminium Rheintal A.G.") == normalise_supplier("Aluminium Rheintal AG")
    assert normalise_supplier("Polychem Benelux B.V.") == normalise_supplier("Polychem Benelux BV")


def test_en_gb_us_spelling_variants_collapse():
    assert normalise_supplier("Aluminium Rheintal AG") == normalise_supplier("Aluminum Rheintal AG")


def test_all_four_aluminium_variants_are_one_supplier():
    v = ["Aluminium Rheintal AG", "Aluminum Rheintal AG", "ALUMINIUM RHEINTAL",
         "Aluminium Rheintal A.G."]
    assert len({normalise_supplier(x) for x in v}) == 1


def test_distinct_suppliers_still_distinct():
    assert normalise_supplier("Stahlwerk Nord") != normalise_supplier("Stahlwerk Sued")
    assert normalise_supplier("Aluminium Rheintal") != normalise_supplier("Aluminium Rheinland")


def test_improvement_groups_on_canonical_key_not_display_name():
    rows = [{"supplier_key": "aluminum rheintal", "supplier_name": "Aluminium Rheintal AG",
             "mapped_category": 1, "calculated_emissions_kgco2e": 100.0, "spend_usd_2022": 50.0,
             "overall_data_quality": 3.0, "calculation_method": "spend_based",
             "mapping_confidence": "high", "data_type": "secondary", "transaction_id": "T1"},
            {"supplier_key": "aluminum rheintal", "supplier_name": "Aluminum Rheintal AG",
             "mapped_category": 1, "calculated_emissions_kgco2e": 200.0, "spend_usd_2022": 80.0,
             "overall_data_quality": 3.0, "calculation_method": "spend_based",
             "mapping_confidence": "high", "data_type": "secondary", "transaction_id": "T2"}]
    table = ImprovementEngine().run(rows, [])
    assert len(table) == 1, "display-name variants must not split one supplier into two groups"
    assert table[0]["emissions_kgco2e"] == 300.0
