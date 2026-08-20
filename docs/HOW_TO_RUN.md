# How to run

```bash
python -m venv .venv
source .venv/bin/activate          # macOS / Linux
pip install -r requirements.txt

streamlit run app.py               # the 12-page dashboard at http://localhost:8501
```

## Rebuild everything from source

```bash
python scripts/prepare_factor_tables.py           # EPA + DEFRA factor tables
python scripts/generate_synthetic_supplier_data.py  # the 936-row messy ledger
python scripts/run_pipeline.py                    # clean → match → calculate → quality → warnings
python scripts/run_uncertainty.py                 # Monte Carlo + improvement priorities
python scripts/create_figures.py                  # the 6 figures
python scripts/create_linkedin.py                 # hero + square + 5 carousel slides
python scripts/validate_outputs.py                # 33 validation checks (non-zero exit on failure)
pytest -q                                         # 82 tests
```

## Note on pandas

`requirements.txt` pins `pandas<3`. pandas 3.x uses a pyarrow-backed string dtype that crashes
Streamlit's table rendering. This is not hypothetical — it was hit during development.

## Using the FULL EPA factor set

The repo ships a documented sample subset (89 of 1,016 NAICS commodities). To use the complete
official file:

1. Download `SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv` from
   <https://pasteur.epa.gov/uploads/10.23719/1531143/SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv>
2. Map its columns to the schema in `data/factors/epa_supply_chain_factors.csv`
   (`factor_id` = `EPA-<naics>`, `factor_value` = the *with-margins* column)
3. Replace the file and re-run `python scripts/run_pipeline.py`

The crosswalk references factors by `factor_id`, so no code changes are needed.
