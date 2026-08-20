"""
Build the emission-factor reference tables.

EPA factors below are REAL values transcribed from:
  U.S. EPA, Supply Chain Greenhouse Gas Emission Factors v1.3 by NAICS-6
  SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv
  https://pasteur.epa.gov/uploads/10.23719/1531143/SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv
  Unit: kg CO2e per 2022 USD, purchaser price. AR5 GWP-100. 1,016 NAICS-6 commodities.

THIS IS A DOCUMENTED SAMPLE SUBSET (~88 of 1,016 commodities) covering the categories the
synthetic ledger touches. It is NOT the full EPA dataset. To use the full set, download the
CSV above and replace data/factors/epa_supply_chain_factors.csv - schema is compatible.

DEFRA/DESNZ activity factors are transcribed from the UK Government GHG Conversion Factors
for Company Reporting (DESNZ/Defra), Open Government Licence v3.0.
  https://www.gov.uk/government/collections/government-conversion-factors-for-company-reporting
Also a documented sample subset.
"""
import csv
import os

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "factors")
os.makedirs(D, exist_ok=True)


def w(name, header, rows):
    with open(os.path.join(D, name), "w", newline="", encoding="utf-8") as f:
        c = csv.writer(f)
        c.writerow(header)
        c.writerows(rows)
    print(f"  wrote {name:34s} {len(rows):4d} rows")


EPA_SRC = "EPA Supply Chain GHG Emission Factors v1.3 (NAICS-6, USD2022, AR5)"
EPA_URL = ("https://pasteur.epa.gov/uploads/10.23719/1531143/"
           "SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv")

EPA = [
 ("327310", "Cement Manufacturing", 3.846, 0.078, 3.924),
 ("112111", "Beef Cattle Ranching and Farming", 2.847, 0.045, 2.893),
 ("327410", "Lime Manufacturing", 1.560, 0.063, 1.623),
 ("486110", "Pipeline Transportation of Crude Oil", 1.619, 0.0, 1.619),
 ("325120", "Industrial Gas Manufacturing", 1.163, 0.048, 1.211),
 ("325199", "All Other Basic Organic Chemical Manufacturing", 1.166, 0.018, 1.184),
 ("325311", "Nitrogenous Fertilizer Manufacturing", 1.114, 0.023, 1.137),
 ("324121", "Asphalt Paving Mixture and Block Manufacturing", 1.093, 0.028, 1.121),
 ("325211", "Plastics Material and Resin Manufacturing", 1.022, 0.024, 1.045),
 ("331313", "Alumina Refining and Primary Aluminum Production", 1.003, 0.014, 1.018),
 ("325180", "Other Basic Inorganic Chemical Manufacturing", 0.974, 0.036, 1.010),
 ("322110", "Pulp Mills", 0.977, 0.025, 1.002),
 ("562111", "Solid Waste Collection", 0.988, 0.0, 0.988),
 ("562212", "Solid Waste Landfill", 0.988, 0.0, 0.988),
 ("562211", "Hazardous Waste Treatment and Disposal", 0.988, 0.0, 0.988),
 ("562920", "Materials Recovery Facilities", 0.988, 0.0, 0.988),
 ("483111", "Deep Sea Freight Transportation", 0.816, 0.0, 0.816),
 ("322130", "Paperboard Mills", 0.789, 0.040, 0.829),
 ("331110", "Iron and Steel Mills and Ferroalloy Manufacturing", 0.769, 0.018, 0.787),
 ("325110", "Petrochemical Manufacturing", 0.794, 0.016, 0.811),
 ("212111", "Bituminous Coal and Lignite Surface Mining", 0.747, 0.094, 0.841),
 ("331315", "Aluminum Sheet, Plate, and Foil Manufacturing", 0.700, 0.021, 0.721),
 ("322121", "Paper (except Newsprint) Mills", 0.603, 0.047, 0.649),
 ("481111", "Scheduled Passenger Air Transportation", 0.644, 0.0, 0.644),
 ("481112", "Scheduled Freight Air Transportation", 0.644, 0.0, 0.644),
 ("313110", "Fiber, Yarn, and Thread Mills", 0.636, 0.023, 0.659),
 ("327320", "Ready-Mix Concrete Manufacturing", 0.540, 0.067, 0.606),
 ("484121", "General Freight Trucking, Long-Distance, Truckload", 0.595, 0.0, 0.595),
 ("484110", "General Freight Trucking, Local", 0.595, 0.0, 0.595),
 ("327211", "Flat Glass Manufacturing", 0.537, 0.060, 0.597),
 ("221310", "Water Supply and Irrigation Systems", 0.578, 0.0, 0.578),
 ("326160", "Plastics Bottle Manufacturing", 0.553, 0.025, 0.579),
 ("485113", "Bus and Other Motor Vehicle Transit Systems", 0.566, 0.0, 0.566),
 ("326112", "Plastics Packaging Film and Sheet Manufacturing", 0.521, 0.023, 0.544),
 ("221210", "Natural Gas Distribution", 0.532, 0.0, 0.532),
 ("325520", "Adhesive Manufacturing", 0.502, 0.029, 0.531),
 ("313210", "Broadwoven Fabric Mills", 0.480, 0.027, 0.507),
 ("336370", "Motor Vehicle Metal Stamping", 0.482, 0.020, 0.503),
 ("322211", "Corrugated and Solid Fiber Box Manufacturing", 0.449, 0.030, 0.479),
 ("482111", "Line-Haul Railroads", 0.466, 0.0, 0.466),
 ("325320", "Pesticide and Other Agricultural Chemical Manufacturing", 0.433, 0.031, 0.463),
 ("331523", "Nonferrous Metal Die-Casting Foundries", 0.438, 0.025, 0.462),
 ("332811", "Metal Heat Treating", 0.368, 0.015, 0.382),
 ("332813", "Electroplating, Plating, Polishing, Anodizing, and Coloring", 0.368, 0.015, 0.382),
 ("326199", "All Other Plastics Product Manufacturing", 0.344, 0.027, 0.371),
 ("331511", "Iron Foundries", 0.349, 0.021, 0.369),
 ("331210", "Iron and Steel Pipe and Tube Manufacturing", 0.343, 0.017, 0.360),
 ("325611", "Soap and Other Detergent Manufacturing", 0.315, 0.040, 0.355),
 ("335911", "Storage Battery Manufacturing", 0.311, 0.026, 0.337),
 ("331420", "Copper Rolling, Drawing, Extruding, and Alloying", 0.316, 0.019, 0.334),
 ("492110", "Couriers and Express Delivery Services", 0.303, 0.0, 0.303),
 ("325510", "Paint and Coating Manufacturing", 0.264, 0.027, 0.291),
 ("332710", "Machine Shops", 0.262, 0.016, 0.278),
 ("336330", "Motor Vehicle Steering and Suspension Components", 0.250, 0.028, 0.278),
 ("324110", "Petroleum Refineries", 0.248, 0.022, 0.270),
 ("336390", "Other Motor Vehicle Parts Manufacturing", 0.242, 0.024, 0.265),
 ("332312", "Fabricated Structural Metal Manufacturing", 0.246, 0.017, 0.262),
 ("531120", "Lessors of Nonresidential Buildings", 0.246, 0.0, 0.246),
 ("332722", "Bolt, Nut, Screw, Rivet, and Washer Manufacturing", 0.222, 0.026, 0.248),
 ("493110", "General Warehousing and Storage", 0.244, 0.0, 0.244),
 ("336111", "Automobile Manufacturing", 0.190, 0.050, 0.240),
 ("333120", "Construction Machinery Manufacturing", 0.201, 0.027, 0.228),
 ("334413", "Semiconductor and Related Device Manufacturing", 0.188, 0.028, 0.215),
 ("561720", "Janitorial Services", 0.214, 0.0, 0.214),
 ("333249", "Other Industrial Machinery Manufacturing", 0.166, 0.019, 0.185),
 ("335312", "Motor and Generator Manufacturing", 0.133, 0.019, 0.152),
 ("721110", "Hotels (except Casino Hotels) and Motels", 0.145, 0.0, 0.145),
 ("335313", "Switchgear and Switchboard Apparatus Manufacturing", 0.153, 0.021, 0.174),
 ("339112", "Surgical and Medical Instrument Manufacturing", 0.119, 0.037, 0.156),
 ("541715", "R&D in the Physical, Engineering, and Life Sciences", 0.156, 0.0, 0.156),
 ("532111", "Passenger Car Rental", 0.110, 0.0, 0.110),
 ("541330", "Engineering Services", 0.103, 0.0, 0.103),
 ("334418", "Printed Circuit Assembly (Electronic Assembly) Manufacturing", 0.068, 0.033, 0.101),
 ("334412", "Bare Printed Circuit Board Manufacturing", 0.080, 0.019, 0.098),
 ("518210", "Data Processing, Hosting, and Related Services", 0.093, 0.0, 0.093),
 ("541512", "Computer Systems Design Services", 0.089, 0.0, 0.089),
 ("541511", "Custom Computer Programming Services", 0.084, 0.0, 0.084),
 ("423610", "Electrical Apparatus and Equipment Merchant Wholesalers", 0.083, 0.0, 0.083),
 ("511210", "Software Publishers", 0.036, 0.045, 0.080),
 ("541611", "Administrative Management and General Management Consulting", 0.078, 0.0, 0.078),
 ("517311", "Wired Telecommunications Carriers", 0.075, 0.0, 0.075),
 ("334112", "Computer Storage Device Manufacturing", 0.040, 0.031, 0.071),
 ("334111", "Electronic Computer Manufacturing", 0.030, 0.028, 0.058),
 ("561320", "Temporary Help Services", 0.051, 0.0, 0.051),
 ("541110", "Offices of Lawyers", 0.041, 0.0, 0.041),
 ("524126", "Direct Property and Casualty Insurance Carriers", 0.033, 0.0, 0.033),
 ("523920", "Portfolio Management", 0.066, 0.0, 0.066),
 ("424690", "Other Chemical and Allied Products Merchant Wholesalers", 0.144, 0.0, 0.144),
 ("811310", "Commercial and Industrial Machinery Repair and Maintenance", 0.136, 0.0, 0.136),
]

w("epa_supply_chain_factors.csv",
  ["factor_id", "naics_code", "naics_title", "factor_value_without_margins", "margins",
   "factor_value", "unit", "currency_year", "gwp_basis", "factor_source", "source_url",
   "is_sample_subset", "note"],
  [[f"EPA-{n}", n, t, a, m, v, "kg CO2e/USD", 2022, "AR5 GWP-100", EPA_SRC, EPA_URL, "yes",
    "Real EPA v1.3 value. Spend-based EEIO factor - US industry average."]
   for n, t, a, m, v in EPA])

DEF_SRC = "UK Government GHG Conversion Factors for Company Reporting (DESNZ/Defra) 2024"
DEF_URL = ("https://www.gov.uk/government/collections/"
           "government-conversion-factors-for-company-reporting")

DEFRA = [
 ("DEFRA-FRT-HGV", "Freight - HGV average laden road", "tonne.km", 0.1071, "4", "WTW avg articulated HGV"),
 ("DEFRA-FRT-RAIL", "Freight - rail", "tonne.km", 0.02556, "4", "UK rail freight"),
 ("DEFRA-FRT-SEA", "Freight - container ship", "tonne.km", 0.01614, "4", "Bulk/container average"),
 ("DEFRA-FRT-AIR", "Freight - air, long haul", "tonne.km", 0.5928, "4", "Long-haul belly freight"),
 ("DEFRA-FRT-VAN", "Freight - van (class III)", "tonne.km", 0.6062, "4", "Light goods vehicle"),
 ("DEFRA-AIR-SH", "Business travel - air short haul economy", "passenger.km", 0.15102, "6", "With RF uplift"),
 ("DEFRA-AIR-LH", "Business travel - air long haul economy", "passenger.km", 0.14787, "6", "With RF uplift"),
 ("DEFRA-RAIL-PAX", "Business travel - national rail", "passenger.km", 0.03546, "6", "UK national rail"),
 ("DEFRA-CAR-AVG", "Business travel - average car", "passenger.km", 0.16843, "6", "Unknown fuel, avg size"),
 ("DEFRA-HOTEL-UK", "Hotel stay - UK", "room.night", 10.4, "6", "Per occupied room night"),
 ("DEFRA-HOTEL-DE", "Hotel stay - Germany", "room.night", 17.1, "6", "Per occupied room night"),
 ("DEFRA-COMMUTE-CAR", "Employee commuting - average car", "passenger.km", 0.16843, "7", "Same basis as travel"),
 ("DEFRA-COMMUTE-BUS", "Employee commuting - local bus", "passenger.km", 0.10312, "7", "Average local bus"),
 ("DEFRA-WASTE-LF", "Waste - mixed commercial to landfill", "tonne", 586.2, "5", "Landfill, mixed C&I"),
 ("DEFRA-WASTE-REC", "Waste - mixed recycling", "tonne", 21.28, "5", "Closed-loop recycling"),
 ("DEFRA-WASTE-INC", "Waste - combustion/incineration", "tonne", 21.28, "5", "Energy from waste"),
 ("DEFRA-WASTE-COMP", "Waste - organic composting", "tonne", 8.91, "5", "Open-air windrow"),
 ("DEFRA-WASTE-HAZ", "Waste - hazardous, treatment", "tonne", 586.2, "5", "PROXY: landfill basis, flagged"),
 ("DEFRA-ELEC-WTT-UK", "Electricity - WTT (upstream) UK grid", "kWh", 0.03625, "3", "Cat 3 only, not Scope 2"),
 ("DEFRA-ELEC-TD-UK", "Electricity - T&D losses UK", "kWh", 0.01830, "3", "T&D losses"),
 ("DEFRA-GAS-WTT", "Natural gas - WTT upstream", "kWh", 0.03410, "3", "Well-to-tank"),
 ("DEFRA-DIESEL-WTT", "Diesel - WTT upstream", "litre", 0.61051, "3", "Well-to-tank avg blend"),
 ("DEFRA-ELEC-GEN-UK", "Electricity generation - UK grid (cat 11 use phase)", "kWh", 0.20705, "11", "Grid average"),
]

w("defra_activity_factors.csv",
  ["factor_id", "activity", "unit", "factor_value", "default_scope3_category", "factor_source",
   "source_url", "currency_year", "is_sample_subset", "note"],
  [[i, a, u, v, c, DEF_SRC, DEF_URL, "n/a", "yes", n] for i, a, u, v, c, n in DEFRA])

w("currency_inflation_rates.csv",
  ["currency", "year", "rate_to_usd", "us_deflator_to_2022", "source", "note"],
  [["USD", 2021, 1.0000, 1.0470, "IMF/ECB annual average", "US CPI 2021->2022"],
   ["USD", 2022, 1.0000, 1.0000, "IMF/ECB annual average", "EPA base year"],
   ["USD", 2023, 1.0000, 0.9600, "IMF/ECB annual average", "deflate 2023->2022"],
   ["USD", 2024, 1.0000, 0.9370, "IMF/ECB annual average", "deflate 2024->2022"],
   ["EUR", 2021, 1.1830, 1.0470, "ECB annual average", "EUR->USD 2021"],
   ["EUR", 2022, 1.0530, 1.0000, "ECB annual average", "EUR->USD 2022"],
   ["EUR", 2023, 1.0810, 0.9600, "ECB annual average", "EUR->USD 2023"],
   ["EUR", 2024, 1.0820, 0.9370, "ECB annual average", "EUR->USD 2024"],
   ["GBP", 2021, 1.3760, 1.0470, "ECB annual average", "GBP->USD 2021"],
   ["GBP", 2022, 1.2370, 1.0000, "ECB annual average", "GBP->USD 2022"],
   ["GBP", 2023, 1.2440, 0.9600, "ECB annual average", "GBP->USD 2023"],
   ["GBP", 2024, 1.2790, 0.9370, "ECB annual average", "GBP->USD 2024"]])

CW = [
 ("RAW_METALS", "steel;stahl;billet;coil;rebar", "1", "EPA-331110", "EPA", "spend", "spend", "high", "Iron & steel mills"),
 ("RAW_METALS", "aluminium;aluminum;alu ingot", "1", "EPA-331313", "EPA", "spend", "spend", "high", "Primary aluminium"),
 ("RAW_METALS", "copper;kupfer;cu wire", "1", "EPA-331420", "EPA", "spend", "spend", "high", "Copper rolling"),
 ("RAW_CHEM", "resin;polymer;polypropylene;granulate", "1", "EPA-325211", "EPA", "spend", "spend", "high", "Plastics resin"),
 ("RAW_CHEM", "solvent;organic chemical;acetone", "1", "EPA-325199", "EPA", "spend", "spend", "medium", "Basic organic chemicals"),
 ("RAW_CHEM", "industrial gas;nitrogen;argon;oxygen", "1", "EPA-325120", "EPA", "spend", "spend", "high", "Industrial gas"),
 ("RAW_CHEM", "paint;coating;lacquer;lack", "1", "EPA-325510", "EPA", "spend", "spend", "high", "Paint & coating"),
 ("RAW_CHEM", "adhesive;glue;kleber", "1", "EPA-325520", "EPA", "spend", "spend", "high", "Adhesives"),
 ("RAW_MINERAL", "cement;zement", "1", "EPA-327310", "EPA", "spend", "spend", "high", "Cement - very high intensity"),
 ("RAW_MINERAL", "concrete;beton;ready-mix", "1", "EPA-327320", "EPA", "spend", "spend", "high", "Ready-mix concrete"),
 ("COMPONENTS", "casting;die-cast;guss", "1", "EPA-331523", "EPA", "spend", "spend", "medium", "Die-casting foundries"),
 ("COMPONENTS", "machined part;cnc;machining", "1", "EPA-332710", "EPA", "spend", "spend", "medium", "Machine shops"),
 ("COMPONENTS", "plating;anodis;anodiz;galvan", "1", "EPA-332813", "EPA", "spend", "spend", "high", "Surface treatment"),
 ("COMPONENTS", "fastener;bolt;screw;schraube", "1", "EPA-332722", "EPA", "spend", "spend", "high", "Fasteners"),
 ("COMPONENTS", "pcb;printed circuit;leiterplatte", "1", "EPA-334412", "EPA", "spend", "spend", "high", "Bare PCB"),
 ("COMPONENTS", "semiconductor;chip;mcu", "1", "EPA-334413", "EPA", "spend", "spend", "high", "Semiconductors"),
 ("COMPONENTS", "battery;akku;zelle", "1", "EPA-335911", "EPA", "spend", "spend", "high", "Storage battery"),
 ("COMPONENTS", "motor;generator", "1", "EPA-335312", "EPA", "spend", "spend", "medium", "Motors"),
 ("COMPONENTS", "vehicle part;bracket;suspension", "1", "EPA-336390", "EPA", "spend", "spend", "medium", "Other vehicle parts"),
 ("PACKAGING", "carton;corrugated;karton;box", "1", "EPA-322211", "EPA", "spend", "spend", "high", "Corrugated box"),
 ("PACKAGING", "film;shrink;folie;stretch", "1", "EPA-326112", "EPA", "spend", "spend", "high", "Packaging film"),
 ("PACKAGING", "paper;papier", "1", "EPA-322121", "EPA", "spend", "spend", "medium", "Paper mills"),
 ("SERVICES_PRO", "consult;beratung;advisory", "1", "EPA-541611", "EPA", "spend", "spend", "high", "Management consulting"),
 ("SERVICES_PRO", "legal;rechtsanwalt;law", "1", "EPA-541110", "EPA", "spend", "spend", "high", "Legal services"),
 ("SERVICES_PRO", "engineering;ingenieur;design service", "1", "EPA-541330", "EPA", "spend", "spend", "high", "Engineering services"),
 ("SERVICES_PRO", "audit;testing;labor;laboratory", "1", "EPA-541715", "EPA", "spend", "spend", "medium", "R&D/testing proxy"),
 ("SERVICES_IT", "software;lizenz;licence;saas;subscription", "1", "EPA-511210", "EPA", "spend", "spend", "high", "Software publishers"),
 ("SERVICES_IT", "cloud;hosting;data cent;rechenzentrum", "1", "EPA-518210", "EPA", "spend", "spend", "high", "Data processing/hosting"),
 ("SERVICES_IT", "telecom;mobilfunk;internet", "1", "EPA-517311", "EPA", "spend", "spend", "high", "Telecom"),
 ("SERVICES_IT", "it service;systemhaus;programming", "1", "EPA-541511", "EPA", "spend", "spend", "medium", "IT services"),
 ("SERVICES_FAC", "cleaning;reinigung;janitor", "1", "EPA-561720", "EPA", "spend", "spend", "high", "Janitorial"),
 ("SERVICES_FAC", "maintenance;wartung;repair", "1", "EPA-811310", "EPA", "spend", "spend", "medium", "Machinery repair"),
 ("SERVICES_HR", "temp staff;zeitarbeit;agency staff", "1", "EPA-561320", "EPA", "spend", "spend", "high", "Temporary help"),
 ("SERVICES_INS", "insurance;versicherung", "1", "EPA-524126", "EPA", "spend", "spend", "high", "P&C insurance"),
 ("CAPEX_IT", "laptop;notebook;desktop;workstation;server", "2", "EPA-334111", "EPA", "spend", "spend", "high", "CAPITAL GOODS not cat 1"),
 ("CAPEX_IT", "storage array;san;nas", "2", "EPA-334112", "EPA", "spend", "spend", "high", "Capital goods - storage"),
 ("CAPEX_MACHINE", "cnc machine;production line;press;anlage", "2", "EPA-333249", "EPA", "spend", "spend", "high", "Capital goods - machinery"),
 ("CAPEX_MACHINE", "forklift;construction machine;bagger", "2", "EPA-333120", "EPA", "spend", "spend", "high", "Capital goods"),
 ("CAPEX_ELEC", "switchgear;transformer;schaltanlage", "2", "EPA-335313", "EPA", "spend", "spend", "medium", "Capital goods - electrical"),
 ("CAPEX_VEHICLE", "company car;fleet vehicle;firmenwagen", "2", "EPA-336111", "EPA", "spend", "spend", "high", "Capital goods - vehicles"),
 ("ENERGY_UPSTREAM", "electricity wtt;grid losses;t&d", "3", "DEFRA-ELEC-WTT-UK", "DEFRA", "activity", "spend", "high", "Cat 3 ONLY not Scope 2"),
 ("ENERGY_UPSTREAM", "gas wtt;natural gas upstream", "3", "DEFRA-GAS-WTT", "DEFRA", "activity", "spend", "high", "Cat 3 well-to-tank"),
 ("ENERGY_UPSTREAM", "diesel wtt;fuel upstream", "3", "DEFRA-DIESEL-WTT", "DEFRA", "activity", "spend", "high", "Cat 3 well-to-tank"),
 ("FREIGHT_IN", "inbound freight;road haulage;spedition;lkw", "4", "DEFRA-FRT-HGV", "DEFRA", "activity", "spend", "high", "Upstream transport"),
 ("FREIGHT_IN", "rail freight;bahnfracht", "4", "DEFRA-FRT-RAIL", "DEFRA", "activity", "spend", "high", "Upstream transport"),
 ("FREIGHT_IN", "sea freight;container;seefracht", "4", "DEFRA-FRT-SEA", "DEFRA", "activity", "spend", "high", "Upstream transport"),
 ("FREIGHT_IN", "air freight;luftfracht", "4", "DEFRA-FRT-AIR", "DEFRA", "activity", "spend", "high", "Upstream transport"),
 ("FREIGHT_IN", "courier;express;paket", "4", "DEFRA-FRT-VAN", "DEFRA", "activity", "spend", "medium", "Courier - van basis"),
 ("WASTE", "waste;abfall;entsorgung;landfill", "5", "DEFRA-WASTE-LF", "DEFRA", "activity", "spend", "high", "Waste in operations"),
 ("WASTE", "recycling;wertstoff", "5", "DEFRA-WASTE-REC", "DEFRA", "activity", "spend", "high", "Recycling"),
 ("WASTE", "hazardous waste;sondermuell", "5", "DEFRA-WASTE-HAZ", "DEFRA", "activity", "spend", "low", "PROXY - flagged"),
 ("TRAVEL", "flight;flug;airline;air travel", "6", "DEFRA-AIR-SH", "DEFRA", "activity", "spend", "high", "Business travel"),
 ("TRAVEL", "hotel;uebernachtung;accommodation", "6", "DEFRA-HOTEL-DE", "DEFRA", "activity", "spend", "high", "Business travel"),
 ("TRAVEL", "rail travel;bahn;train ticket", "6", "DEFRA-RAIL-PAX", "DEFRA", "activity", "spend", "high", "Business travel"),
 ("TRAVEL", "car rental;mietwagen", "6", "DEFRA-CAR-AVG", "DEFRA", "activity", "spend", "medium", "Business travel"),
 ("COMMUTING", "commuting;pendler;employee travel survey", "7", "DEFRA-COMMUTE-CAR", "DEFRA", "activity", "spend", "medium", "Employee commuting"),
 ("LEASED_UP", "leased warehouse;lager miete;upstream lease", "8", "EPA-493110", "EPA", "spend", "spend", "medium", "Upstream leased assets"),
 ("LEASED_UP", "leased office;buero miete", "8", "EPA-531120", "EPA", "spend", "spend", "medium", "Upstream leased assets"),
 ("FREIGHT_OUT", "customer delivery;outbound;kundenlieferung", "9", "DEFRA-FRT-HGV", "DEFRA", "activity", "spend", "high", "DOWNSTREAM not cat 4"),
 ("PROCESSING", "contract processing;lohnfertigung;toll processing", "10", "EPA-332710", "EPA", "spend", "spend", "medium", "Processing of sold products"),
 ("USE_PHASE", "product electricity use;use phase", "11", "DEFRA-ELEC-GEN-UK", "DEFRA", "activity", "spend", "medium", "Use of sold products"),
 ("EOL", "product disposal;end of life;ruecknahme", "12", "DEFRA-WASTE-LF", "DEFRA", "activity", "spend", "low", "EoL of sold products"),
 ("LEASED_DOWN", "leased equipment out;vermietung", "13", "EPA-532111", "EPA", "spend", "spend", "low", "Downstream leased assets"),
 ("FRANCHISE", "franchise;franchisenehmer", "14", "EPA-531120", "EPA", "spend", "spend", "low", "Franchises"),
 ("INVESTMENT", "investment;beteiligung;portfolio", "15", "EPA-523920", "EPA", "spend", "spend", "low", "Investments - PCAF preferred"),
]

w("factor_crosswalk.csv",
  ["internal_category", "purchase_description_keywords", "scope3_category", "factor_id",
   "factor_source", "preferred_method", "fallback_method", "mapping_confidence", "mapping_note"],
  [list(r) for r in CW])

print("\nFactor tables built.")
