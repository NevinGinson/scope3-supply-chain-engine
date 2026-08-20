"""
Cleaning engine — supplier names, deduplication, dates, missing values.

The first and least glamorous stage of the pipeline, and the one that decides whether
everything downstream is trustworthy. If "Stahlwerk Nord GmbH", "STAHLWERK NORD GMBH" and
"Stahlwerk  Nord Gmbh." stay as three suppliers, the hotspot ranking is wrong and the
supplier-engagement list is wrong with it.

No fuzzy-matching library is used. Normalisation is deterministic and inspectable, because an
auditor has to be able to follow why two rows were merged.
"""
from __future__ import annotations

import re
import unicodedata
from datetime import datetime
from typing import Any, Dict, List

# Legal-form suffixes stripped when building the canonical key. Kept in a named constant so a
# reviewer can see exactly what is being removed.
LEGAL_FORMS = ["gmbh & co kg", "gmbh und co kg", "gmbh", "ag", "se", "kg", "ohg", "bv", "b v",
               "nv", "n v", "ltd", "limited", "plc", "inc", "llc", "sa", "s a", "as", "a s",
               "ab", "oy", "aps", "spa", "s p a", "srl", "s r l", "sarl", "gbr", "ug", "kgaa",
               "co", "company", "group", "holding"]

UMLAUT = {"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", "Ä": "ae", "Ö": "oe", "Ü": "ue",
          "é": "e", "è": "e", "á": "a", "à": "a", "ø": "o", "å": "a", "æ": "ae"}

# EN-GB / EN-US spelling variants that appear in real supplier master data. Applied to the
# canonical key only, so the display name still shows what the supplier actually wrote.
SPELLING_VARIANTS = {"aluminium": "aluminum", "sulphur": "sulfur", "sulphate": "sulfate",
                     "centre": "center", "fibre": "fiber", "litre": "liter",
                     "organisation": "organization", "technologie": "technology"}

COUNTRY_MAP = {
    "de": "DE", "germany": "DE", "deutschland": "DE", "ger": "DE",
    "nl": "NL", "netherlands": "NL", "holland": "NL",
    "fr": "FR", "france": "FR", "pl": "PL", "poland": "PL", "polen": "PL",
    "se": "SE", "sweden": "SE", "tw": "TW", "taiwan": "TW",
    "ie": "IE", "ireland": "IE", "at": "AT", "austria": "AT",
    "dk": "DK", "denmark": "DK", "cz": "CZ", "czechia": "CZ", "czech republic": "CZ",
}

DATE_FORMATS = ["%Y-%m-%d", "%d.%m.%Y", "%m/%d/%Y", "%d-%b-%Y", "%d/%m/%Y", "%Y/%m/%d"]


def strip_accents(s: str) -> str:
    for k, v in UMLAUT.items():
        s = s.replace(k, v)
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c))


def normalise_supplier(raw: str) -> str:
    """Canonical key for a supplier name. Deterministic, inspectable, no fuzzy matching."""
    if not raw:
        return ""
    s = strip_accents(raw).lower()
    # collapse single-letter abbreviations BEFORE splitting on punctuation, so "A.G." becomes
    # "ag" rather than the tokens "a g" (which would never match the legal-form list)
    s = re.sub(r"\b([a-z])\.\s*(?=[a-z]\.)", r"\1", s)
    s = re.sub(r"\b([a-z])\.", r"\1", s)
    s = re.sub(r"[.,;:'\"()]", " ", s)      # remaining punctuation -> space
    s = re.sub(r"[^a-z0-9&\s-]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    for gb, us in SPELLING_VARIANTS.items():   # normalise EN-GB -> EN-US on the key only
        s = re.sub(rf"\b{gb}\b", us, s)
    # strip trailing legal forms repeatedly ("x gmbh & co kg" -> "x")
    changed = True
    while changed:
        changed = False
        for lf in sorted(LEGAL_FORMS, key=len, reverse=True):
            if s.endswith(" " + lf):
                s = s[: -(len(lf) + 1)].strip()
                changed = True
    return re.sub(r"\s+", " ", s).strip()


def display_name(raw: str) -> str:
    """Human-readable canonical name (title case, accents folded, single spaces)."""
    s = re.sub(r"\s+", " ", strip_accents(raw or "")).strip(" .,;:")
    return s.title() if s and (s.isupper() or s.islower()) else s


def clean_country(raw: str) -> str:
    if not raw:
        return ""
    s = strip_accents(raw).strip().lower()
    return COUNTRY_MAP.get(s, raw.strip().upper()[:3])


def clean_date(raw: str):
    """Parse the four injected date formats. Returns (iso_date, year) or ('', None)."""
    if not raw:
        return "", None
    s = raw.strip()
    for fmt in DATE_FORMATS:
        try:
            d = datetime.strptime(s, fmt)
            return d.strftime("%Y-%m-%d"), d.year
        except ValueError:
            continue
    m = re.search(r"(19|20)\d{2}", s)
    return "", int(m.group(0)) if m else None


def clean_number(raw: str):
    """Parse numbers with thousands separators, negatives, stray spaces. None if unusable."""
    if raw is None:
        return None
    s = str(raw).strip().replace(" ", "")
    if not s:
        return None
    neg = s.startswith("-")
    s = s.lstrip("+-")
    # 1,234.56 (US) vs 1.234,56 (DE)
    if "," in s and "." in s:
        s = s.replace(",", "") if s.rfind(".") > s.rfind(",") else s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".") if len(s.split(",")[-1]) <= 2 else s.replace(",", "")
    try:
        v = float(s)
    except ValueError:
        return None
    return -v if neg else v


def clean_category(raw: str):
    """'Category 4', '4', '' -> 4 or None."""
    if not raw:
        return None
    m = re.search(r"\d+", str(raw))
    if not m:
        return None
    c = int(m.group(0))
    return c if 1 <= c <= 15 else None


class CleaningEngine:
    def __init__(self, rows: List[Dict[str, Any]]):
        self.raw = rows
        self.stats: Dict[str, Any] = {}
        self.supplier_map: Dict[str, str] = {}   # canonical key -> display name
        self.name_variants: Dict[str, set] = {}

    def run(self) -> List[Dict[str, Any]]:
        out = []
        seen_invoice: Dict[str, str] = {}
        n_dupe_invoice = 0
        n_bad_date = 0
        n_missing_spend = 0
        n_missing_currency = 0
        n_missing_category = 0
        n_negative = 0

        for r in self.raw:
            key = normalise_supplier(r["supplier_raw"])
            if key and key not in self.supplier_map:
                self.supplier_map[key] = display_name(r["supplier_raw"])
            self.name_variants.setdefault(key, set()).add(r["supplier_raw"])

            iso, yr = clean_date(r["date_raw"])
            if not iso:
                n_bad_date += 1
            spend = clean_number(r["spend_amount_raw"])
            if spend is None:
                n_missing_spend += 1
            elif spend < 0:
                n_negative += 1
            cur = (r["currency_raw"] or "").strip().upper()
            if not cur:
                n_missing_currency += 1
            cat = clean_category(r["scope3_category_raw"])
            if cat is None:
                n_missing_category += 1

            inv = (r["invoice_id"] or "").strip()
            is_dupe = inv in seen_invoice
            if is_dupe:
                n_dupe_invoice += 1
            else:
                seen_invoice[inv] = r["transaction_id"]

            out.append({
                "transaction_id": r["transaction_id"],
                "invoice_id": inv,
                "supplier_key": key,
                "supplier_name": self.supplier_map.get(key, ""),
                "supplier_raw": r["supplier_raw"],
                "supplier_id": (r["supplier_id_raw"] or "").strip(),
                "supplier_country": clean_country(r["supplier_country"]),
                "buyer_country": clean_country(r["buyer_country"]),
                "date": iso,
                "year": yr,
                "fiscal_year": r["fiscal_year"],
                "scope3_category": cat,
                "scope3_category_raw": r["scope3_category_raw"],
                "purchase_description": (r["purchase_description"] or "").strip(),
                "internal_category": (r["internal_category"] or "").strip(),
                "cost_center": r["cost_center"],
                "business_unit": r["business_unit"],
                "spend_amount": spend,
                "currency": cur,
                "price_year": clean_number(r["price_year_raw"]),
                "quantity": clean_number(r["quantity_raw"]),
                "unit_raw": (r["unit_raw"] or "").strip(),
                "activity_type": (r["activity_type_raw"] or "").strip().lower(),
                "supplier_reported_emissions_kgco2e": clean_number(
                    r["supplier_reported_emissions_kgco2e"]),
                "supplier_reported_emission_factor": clean_number(
                    r["supplier_reported_emission_factor"]),
                "supplier_reported_factor_unit": r["supplier_reported_factor_unit"],
                "transport_mode": (r["transport_mode_raw"] or "").strip().lower(),
                "distance": clean_number(r["distance_raw"]),
                "distance_unit_raw": (r["distance_unit_raw"] or "").strip(),
                "mass": clean_number(r["mass_raw"]),
                "mass_unit_raw": (r["mass_unit_raw"] or "").strip(),
                "waste_treatment": (r["waste_treatment_raw"] or "").strip().lower(),
                "employee_count": clean_number(r["employee_count_raw"]),
                "data_source": (r["data_source_raw"] or "").strip(),
                "notes": r["notes_raw"],
                "is_duplicate_invoice": is_dupe,
                "is_credit_note": bool(spend is not None and spend < 0),
                "cleaning_notes": "",
            })

        merged = sum(1 for k, v in self.name_variants.items() if len(v) > 1)
        self.stats = {
            "rows_in": len(self.raw),
            "rows_out": len(out),
            "raw_supplier_strings": len({r["supplier_raw"] for r in self.raw}),
            "unique_suppliers_after_cleaning": len(self.supplier_map),
            "suppliers_with_merged_variants": merged,
            "duplicate_invoice_rows": n_dupe_invoice,
            "unparseable_dates": n_bad_date,
            "missing_spend": n_missing_spend,
            "missing_currency": n_missing_currency,
            "missing_category": n_missing_category,
            "credit_notes": n_negative,
        }
        return out

    def variant_examples(self, limit: int = 8):
        """Supplier names that were merged — shown in the app so the merge is auditable."""
        rows = [(self.supplier_map[k], sorted(v)) for k, v in self.name_variants.items()
                if len(v) > 1 and k]
        rows.sort(key=lambda kv: -len(kv[1]))
        return rows[:limit]
