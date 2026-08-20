"""
Generate the synthetic messy supplier ledger.

SYNTHETIC PROCUREMENT DATASET designed to reproduce realistic Scope 3 data-quality problems,
processed using real open emission-factor sources. It does NOT represent a real company.

Deliberate problems injected (each is a real thing that happens in procurement exports):
  - the same supplier written many ways (GmbH/Gmbh/GMBH, trailing punctuation, typos)
  - duplicate and missing supplier IDs
  - four date formats
  - mixed currencies (EUR/USD/GBP) and missing currency
  - spend booked in different price years
  - missing spend, missing quantity, missing unit
  - negative lines (credits/refunds)
  - inconsistent units (kg vs KG vs kilogram vs t vs tonnes vs to)
  - activity data and spend on the same row (method ambiguity)
  - supplier-reported emissions on some rows (primary data)
  - supplier-reported factors on some rows
  - duplicated invoices (double-counting trap)
  - freight billed inside a goods line AND separately (double-counting trap)
  - Cat 4 vs Cat 9 confusion, Cat 1 vs Cat 2 overlap
  - deliberately wrong category codes for validation to catch
  - missing Scope 3 category, missing NAICS
  - outlier intensities

Run:  python scripts/generate_synthetic_supplier_data.py
"""
import csv
import os
import random

random.seed(42)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "raw")
os.makedirs(OUT, exist_ok=True)

COLS = ["transaction_id", "invoice_id", "supplier_raw", "supplier_id_raw", "supplier_country",
        "buyer_country", "date_raw", "fiscal_year", "scope3_category_raw", "purchase_description",
        "commodity_description", "internal_category", "cost_center", "business_unit",
        "spend_amount_raw", "currency_raw", "price_year_raw", "quantity_raw", "unit_raw",
        "activity_type_raw", "supplier_reported_emissions_kgco2e", "supplier_reported_emission_factor",
        "supplier_reported_factor_unit", "transport_mode_raw", "distance_raw", "distance_unit_raw",
        "mass_raw", "mass_unit_raw", "waste_treatment_raw", "employee_count_raw",
        "data_source_raw", "notes_raw"]

# (canonical supplier, [messy spellings], country, internal_category, description, cat)
SUPPLIERS = [
 ("Stahlwerk Nord GmbH", ["Stahlwerk Nord GmbH", "STAHLWERK NORD GMBH", "Stahlwerk Nord Gmbh.",
                          "Stahlwerk  Nord GmbH", "Stahlwerk Nord"], "DE", "RAW_METALS",
  "Steel coil S235JR", "1"),
 ("Aluminium Rheintal AG", ["Aluminium Rheintal AG", "Aluminum Rheintal AG", "ALUMINIUM RHEINTAL",
                            "Aluminium Rheintal A.G."], "DE", "RAW_METALS", "Aluminium ingot A356", "1"),
 ("Kupferwerke Sued", ["Kupferwerke Sued", "Kupferwerke Süd", "KUPFERWERKE SUED GmbH"], "DE",
  "RAW_METALS", "Copper wire rod", "1"),
 ("PolyChem Benelux BV", ["PolyChem Benelux BV", "Polychem Benelux B.V.", "POLYCHEM BENELUX"],
  "NL", "RAW_CHEM", "PP resin granulate", "1"),
 ("Rhein Solvents GmbH", ["Rhein Solvents GmbH", "Rhein Solvents"], "DE", "RAW_CHEM",
  "Industrial solvent acetone", "1"),
 ("AirGas Industrie", ["AirGas Industrie", "Airgas Industrie GmbH", "AIRGAS INDUSTRIE"], "FR",
  "RAW_CHEM", "Industrial gas nitrogen bulk", "1"),
 ("Lackfabrik Weber", ["Lackfabrik Weber", "Lackfabrik Weber KG", "LACKFABRIK WEBER"], "DE",
  "RAW_CHEM", "Powder coating paint", "1"),
 ("Giesserei Ostwald", ["Giesserei Ostwald", "Gießerei Ostwald", "GIESSEREI OSTWALD GmbH"], "DE",
  "COMPONENTS", "Aluminium die-cast housing", "1"),
 ("Praezision CNC Technik", ["Praezision CNC Technik", "Präzision CNC Technik",
                             "PRAEZISION CNC TECHNIK GMBH"], "DE", "COMPONENTS",
  "CNC machined part bracket", "1"),
 ("Galvanik Partner GmbH", ["Galvanik Partner GmbH", "Galvanik Partner"], "PL", "COMPONENTS",
  "Zinc plating service anodising", "1"),
 ("Schrauben Mueller", ["Schrauben Mueller", "Schrauben Müller", "SCHRAUBEN MUELLER OHG"], "DE",
  "COMPONENTS", "Fastener bolt M8 assortment", "1"),
 ("Nordic PCB AB", ["Nordic PCB AB", "NORDIC PCB", "Nordic P.C.B. AB"], "SE", "COMPONENTS",
  "Bare printed circuit board 4-layer", "1"),
 ("SemiSource Asia Ltd", ["SemiSource Asia Ltd", "Semisource Asia Limited", "SEMISOURCE ASIA"],
  "TW", "COMPONENTS", "Semiconductor MCU controller", "1"),
 ("CellPower Batterien", ["CellPower Batterien", "Cellpower Batterien GmbH", "CELLPOWER"], "DE",
  "COMPONENTS", "Battery cell module akku", "1"),
 ("Verpackung Rhein GmbH", ["Verpackung Rhein GmbH", "Verpackung Rhein", "VERPACKUNG RHEIN GMBH"],
  "DE", "PACKAGING", "Corrugated carton box", "1"),
 ("FolienTech", ["FolienTech", "Folientech GmbH", "FOLIENTECH"], "DE", "PACKAGING",
  "Stretch film shrink wrap", "1"),
 ("McKinsey Deutschland", ["McKinsey Deutschland", "Mckinsey Deutschland GmbH"], "DE",
  "SERVICES_PRO", "Management consulting beratung", "1"),
 ("Kanzlei Hoffmann", ["Kanzlei Hoffmann", "KANZLEI HOFFMANN Rechtsanwalt"], "DE", "SERVICES_PRO",
  "Legal services rechtsanwalt", "1"),
 ("TUV Pruefzentrum", ["TUV Pruefzentrum", "TÜV Prüfzentrum", "TUEV PRUEFZENTRUM"], "DE",
  "SERVICES_PRO", "Testing laboratory audit", "1"),
 ("SAP SE", ["SAP SE", "S.A.P. SE", "SAP"], "DE", "SERVICES_IT", "Software licence subscription", "1"),
 ("CloudHost EU", ["CloudHost EU", "Cloudhost EU B.V.", "CLOUDHOST"], "IE", "SERVICES_IT",
  "Cloud hosting data centre", "1"),
 ("Telekom Business", ["Telekom Business", "TELEKOM BUSINESS", "Telekom Business GmbH"], "DE",
  "SERVICES_IT", "Telecom mobilfunk contract", "1"),
 ("Reinigung Service Plus", ["Reinigung Service Plus", "REINIGUNG SERVICE PLUS"], "DE",
  "SERVICES_FAC", "Cleaning reinigung facility", "1"),
 ("Zeitarbeit Rhein", ["Zeitarbeit Rhein", "ZEITARBEIT RHEIN GmbH"], "DE", "SERVICES_HR",
  "Temp staff zeitarbeit", "1"),
 ("Allianz Versicherung", ["Allianz Versicherung", "ALLIANZ VERSICHERUNG AG"], "DE",
  "SERVICES_INS", "Insurance versicherung premium", "1"),
 ("Dell Technologies", ["Dell Technologies", "DELL TECHNOLOGIES GmbH", "Dell Tech."], "IE",
  "CAPEX_IT", "Laptop notebook fleet purchase", "2"),
 ("Maschinenbau Kessler", ["Maschinenbau Kessler", "MASCHINENBAU KESSLER AG"], "DE",
  "CAPEX_MACHINE", "CNC machine production line anlage", "2"),
 ("Siemens Elektrotechnik", ["Siemens Elektrotechnik", "SIEMENS ELEKTROTECHNIK"], "DE",
  "CAPEX_ELEC", "Switchgear transformer schaltanlage", "2"),
 ("Stadtwerke Energie", ["Stadtwerke Energie", "STADTWERKE ENERGIE AG"], "DE", "ENERGY_UPSTREAM",
  "Electricity WTT grid losses", "3"),
 ("Spedition Brenner", ["Spedition Brenner", "SPEDITION BRENNER GMBH", "Spedition  Brenner"],
  "AT", "FREIGHT_IN", "Inbound freight road haulage lkw", "4"),
 ("Rail Cargo Europe", ["Rail Cargo Europe", "RAIL CARGO EUROPE"], "AT", "FREIGHT_IN",
  "Rail freight bahnfracht", "4"),
 ("Maersk Line", ["Maersk Line", "MAERSK LINE A/S", "Maersk"], "DK", "FREIGHT_IN",
  "Sea freight container seefracht", "4"),
 ("DHL Express", ["DHL Express", "DHL EXPRESS GmbH", "D.H.L. Express"], "DE", "FREIGHT_IN",
  "Courier express paket service", "4"),
 ("Entsorgung Sued GmbH", ["Entsorgung Sued GmbH", "Entsorgung Süd GmbH", "ENTSORGUNG SUED"],
  "DE", "WASTE", "Waste abfall entsorgung landfill", "5"),
 ("Wertstoff Recycling", ["Wertstoff Recycling", "WERTSTOFF RECYCLING GmbH"], "DE", "WASTE",
  "Recycling wertstoff collection", "5"),
 ("Lufthansa Group", ["Lufthansa Group", "LUFTHANSA GROUP AG", "Lufthansa"], "DE", "TRAVEL",
  "Flight air travel business", "6"),
 ("Marriott Hotels", ["Marriott Hotels", "MARRIOTT HOTELS", "Marriott"], "DE", "TRAVEL",
  "Hotel uebernachtung accommodation", "6"),
 ("Deutsche Bahn", ["Deutsche Bahn", "DEUTSCHE BAHN AG", "DB"], "DE", "TRAVEL",
  "Rail travel bahn ticket", "6"),
 ("HR Mobility Survey", ["HR Mobility Survey", "HR MOBILITY SURVEY"], "DE", "COMMUTING",
  "Employee commuting pendler survey", "7"),
 ("Logistikpark Mieter", ["Logistikpark Mieter", "LOGISTIKPARK MIETER GmbH"], "DE", "LEASED_UP",
  "Leased warehouse lager miete", "8"),
 ("Kundenlogistik West", ["Kundenlogistik West", "KUNDENLOGISTIK WEST"], "DE", "FREIGHT_OUT",
  "Customer delivery outbound kundenlieferung", "9"),
 ("Lohnfertigung Partner", ["Lohnfertigung Partner", "LOHNFERTIGUNG PARTNER GmbH"], "CZ",
  "PROCESSING", "Contract processing lohnfertigung", "10"),
 ("Product Use Modelling", ["Product Use Modelling", "PRODUCT USE MODELLING"], "DE", "USE_PHASE",
  "Product electricity use phase", "11"),
 ("Ruecknahme Service", ["Ruecknahme Service", "Rücknahme Service GmbH"], "DE", "EOL",
  "Product disposal end of life ruecknahme", "12"),
 ("Vermietung Technik", ["Vermietung Technik", "VERMIETUNG TECHNIK GmbH"], "DE", "LEASED_DOWN",
  "Leased equipment out vermietung", "13"),
 ("Franchise Partner Nord", ["Franchise Partner Nord", "FRANCHISE PARTNER NORD"], "DE",
  "FRANCHISE", "Franchise franchisenehmer utility", "14"),
 ("Beteiligung Holding", ["Beteiligung Holding", "BETEILIGUNG HOLDING GmbH"], "DE", "INVESTMENT",
  "Investment beteiligung portfolio", "15"),
]

BU = ["Manufacturing", "Logistics", "R&D", "Corporate", "Sales"]
CC = ["CC-1010", "CC-1020", "CC-2010", "CC-3050", "CC-4000", "CC-5500"]
CUR = ["EUR", "EUR", "EUR", "USD", "GBP"]
COUNTRY_ALIAS = {"DE": ["DE", "Germany", "Deutschland", "GER", "de"],
                 "NL": ["NL", "Netherlands", "Holland"], "FR": ["FR", "France"],
                 "PL": ["PL", "Poland", "Polen"], "SE": ["SE", "Sweden"],
                 "TW": ["TW", "Taiwan"], "IE": ["IE", "Ireland"], "AT": ["AT", "Austria"],
                 "DK": ["DK", "Denmark"], "CZ": ["CZ", "Czechia", "Czech Republic"]}

ACTIVITY_UNITS = {
 "4": [("tonne.km", ["tonne.km", "tkm", "t-km", "Tonne.km"]), ],
 "5": [("tonne", ["tonne", "t", "to", "tonnes", "T"]), ("kg", ["kg", "KG", "kilogram"])],
 "6": [("passenger.km", ["passenger.km", "pkm", "p-km"]), ("room.night", ["room.night", "nights", "night"])],
 "7": [("passenger.km", ["passenger.km", "pkm"])],
 "3": [("kWh", ["kWh", "KWH", "kwh"]), ("litre", ["litre", "l", "L", "liter"])],
 "9": [("tonne.km", ["tonne.km", "tkm"])],
 "11": [("kWh", ["kWh", "kwh"])],
 "12": [("tonne", ["tonne", "t"])],
}

def date_fmt(y, m, d, style):
    if style == 0:
        return f"{y}-{m:02d}-{d:02d}"
    if style == 1:
        return f"{d:02d}.{m:02d}.{y}"
    if style == 2:
        return f"{m:02d}/{d:02d}/{y}"
    return f"{d:02d}-{['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][m-1]}-{y}"


def blank(p):
    return random.random() < p


rows = []
tid = 0
invoice_pool = []

for i in range(900):
    canon, spellings, ctry, icat, desc, cat = random.choice(SUPPLIERS)
    tid += 1
    txn = f"TX-{tid:05d}"
    inv = f"INV-{random.randint(100000, 999999)}"
    invoice_pool.append((inv, canon))

    sup = random.choice(spellings)
    sid = "" if blank(0.07) else f"SUP-{abs(hash(canon)) % 900 + 100}"
    if blank(0.04):                      # duplicate/incorrect supplier id
        sid = f"SUP-{random.randint(100, 999)}"

    sc = random.choice(COUNTRY_ALIAS.get(ctry, [ctry]))
    bc = random.choice(["DE", "Germany", "DE ", "Deutschland"])
    y = random.choice([2023, 2023, 2024, 2024, 2024])
    m, d = random.randint(1, 12), random.randint(1, 28)
    date = date_fmt(y, m, d, random.randint(0, 3))

    cat_raw = cat
    if blank(0.06):
        cat_raw = ""                                   # missing category
    elif blank(0.05):
        cat_raw = random.choice(["1", "4", "9", "2"])   # deliberately wrong
    elif blank(0.10):
        cat_raw = f"Category {cat}"                    # inconsistent format

    cur = random.choice(CUR)
    py = random.choice([y, y, y - 1])
    spend = round(random.uniform(400, 90000), 2)
    if icat in ("RAW_METALS", "CAPEX_MACHINE"):
        spend = round(random.uniform(20000, 450000), 2)

    spend_raw, cur_raw = f"{spend}", cur
    if blank(0.05):
        spend_raw = ""                                  # missing spend
    if blank(0.05):
        cur_raw = ""                                    # missing currency
    if blank(0.03):
        spend_raw = f"-{spend}"                         # credit note / refund
    if blank(0.03):
        spend_raw = f"{spend:,.2f}"                     # thousands separator

    qty = unit = act_type = ""
    mode = dist = dist_u = mass = mass_u = waste = emp = ""
    if cat in ACTIVITY_UNITS and not blank(0.25):
        base_unit, variants = random.choice(ACTIVITY_UNITS[cat])
        unit = random.choice(variants)
        qty = f"{round(random.uniform(50, 40000), 1)}"
        act_type = {"4": "freight", "9": "freight", "5": "waste", "6": "travel",
                    "7": "commuting", "3": "energy", "11": "energy", "12": "waste"}.get(cat, "")
        if blank(0.10):
            unit = ""                                   # missing unit
        if blank(0.08):
            qty = ""                                    # missing quantity
        if cat in ("4", "9"):
            mode = random.choice(["road", "Road", "ROAD", "rail", "sea", "air", ""])
            dist = f"{round(random.uniform(80, 9000))}"
            dist_u = random.choice(["km", "KM", "kilometre", ""])
            mass = f"{round(random.uniform(0.5, 26), 2)}"
            mass_u = random.choice(["t", "tonne", "to", "kg", ""])
        if cat == "5":
            waste = random.choice(["landfill", "Landfill", "recycling", "hazardous waste",
                                   "incineration", ""])
        if cat == "7":
            emp = f"{random.randint(80, 1200)}"

    sup_em = sup_ef = sup_ef_u = ""
    if blank(0.14):                                     # supplier-specific primary data
        sup_em = f"{round(spend * random.uniform(0.05, 0.9), 1)}"
        if blank(0.3):
            sup_ef = f"{round(random.uniform(0.02, 1.2), 4)}"
            sup_ef_u = random.choice(["kg CO2e/EUR", "kgCO2e/unit", "kg CO2e/kg"])

    src = random.choice(["ERP export", "erp export", "Supplier portal", "Manual entry",
                         "Travel agency file", "Waste contractor report", "PCF from supplier"])
    note = ""
    if sup_em and qty:
        note = "Both supplier emissions and activity data present - method unclear"
    if blank(0.04):
        note = "Freight may be included in goods price - check double counting"
    if blank(0.03):
        note = "Suspected duplicate of earlier invoice"

    rows.append([txn, inv, sup, sid, sc, bc, date, y, cat_raw, desc, desc, icat,
                 random.choice(CC), random.choice(BU), spend_raw, cur_raw, py, qty, unit,
                 act_type, sup_em, sup_ef, sup_ef_u, mode, dist, dist_u, mass, mass_u,
                 waste, emp, src, note])

# ---- inject explicit duplicate invoices (double-counting trap) ----
for inv, canon in random.sample(invoice_pool, 18):
    src_rows = [r for r in rows if r[1] == inv]
    if not src_rows:
        continue
    dup = list(src_rows[0])
    tid += 1
    dup[0] = f"TX-{tid:05d}"
    dup[31] = "Re-booked invoice - potential duplicate"
    rows.append(dup)

# ---- inject freight-billed-twice trap ----
for _ in range(12):
    tid += 1
    rows.append([f"TX-{tid:05d}", f"INV-{random.randint(100000,999999)}", "Spedition Brenner",
                 "SUP-401", "AT", "DE", "15.06.2024", 2024, "4",
                 "Freight surcharge already in goods price", "Inbound freight road haulage",
                 "FREIGHT_IN", "CC-2010", "Logistics", f"{round(random.uniform(500,8000),2)}",
                 "EUR", 2024, "", "", "freight", "", "", "", "road", "600", "km", "12", "t",
                 "", "", "ERP export",
                 "Freight already included in supplier goods factor - double counting risk"])

# ---- outlier intensity rows ----
for _ in range(6):
    tid += 1
    rows.append([f"TX-{tid:05d}", f"INV-{random.randint(100000,999999)}", "Stahlwerk Nord GmbH",
                 "SUP-401", "DE", "DE", "2024-03-11", 2024, "1", "Steel coil S235JR",
                 "Steel coil", "RAW_METALS", "CC-1010", "Manufacturing", "120.00", "EUR", 2024,
                 "", "", "", f"{round(random.uniform(80000,200000),1)}", "", "", "", "", "",
                 "", "", "", "", "Supplier portal",
                 "Reported emissions implausibly high vs spend - outlier check"])

with open(os.path.join(OUT, "supplier_transactions_messy.csv"), "w", newline="",
          encoding="utf-8") as f:
    c = csv.writer(f)
    c.writerow(COLS)
    c.writerows(rows)

cats = sorted({(r[8] or "").replace("Category ", "").strip() for r in rows} - {""},
              key=lambda x: int(x) if x.isdigit() else 99)
print(f"  wrote supplier_transactions_messy.csv  {len(rows)} rows, {len(COLS)} columns")
print(f"  scope3 categories present in raw data: {cats}")
print(f"  rows with supplier-reported emissions: {sum(1 for r in rows if r[20])}")
print(f"  rows with missing spend: {sum(1 for r in rows if not r[14])}")
print(f"  rows with missing currency: {sum(1 for r in rows if not r[15])}")
print(f"  rows with missing category: {sum(1 for r in rows if not r[8])}")
print(f"  negative/credit rows: {sum(1 for r in rows if r[14].startswith('-'))}")
print(f"  duplicate invoice ids: "
      f"{len(rows) - len({r[1] for r in rows})}")
