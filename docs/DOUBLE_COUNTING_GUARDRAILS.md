# Double-Counting Guardrails

The failure mode that quietly inflates Scope 3 inventories. The engine **flags** these with
enough context for a human to decide; it does not silently "fix" them, because most of them
cannot be resolved without knowing what the business actually bought.

## The nine guardrails

| Type | Severity | What it catches |
|---|---|---|
| `duplicate_invoice` | high | The same invoice booked twice |
| `mixed_method` | high | Supplier-reported emissions AND activity/spend on one row — only one may be counted |
| `outlier_intensity` | high | Intensity far above the 95th percentile — likely a unit error or misreported value |
| `freight_in_goods_price` | medium | Freight inside the supplier's price AND invoiced separately (Cat 1 vs Cat 4 overlap) |
| `category_overlap` | medium | Ledger category disagrees with the crosswalk |
| `cat4_cat9_confusion` | medium | Upstream vs downstream transport confusion |
| `cat3_scope12_overlap` | medium | Cat 3 must be upstream WTT/T&D only — the energy itself is Scope 1 or 2 |
| `supplier_month_category_repeat` | medium | Many lines for the same supplier/category/month |
| `negative_line` | low | Credit/refund — confirm the original is in scope |
| `inconsistent_unit` | low | Quantity present but unit unrecognised |

## Result on this dataset

**176 warnings** raised across 936 rows:

| Type | Count |
|---|---|
| freight_in_goods_price | 49 |
| category_overlap | 25 |
| mixed_method | 24 |
| negative_line | 24 |
| duplicate_invoice | 19 |
| outlier_intensity | 17 |
| inconsistent_unit | 9 |
| supplier_month_category_repeat | 7 |
| cat4_cat9_confusion | 2 |

Each carries the transaction, invoice, supplier, category, **emissions at risk**, and a plain
explanation — exported to `data/processed/double_counting_warnings.csv`.

## Why flag rather than auto-correct

Whether freight is genuinely inside a supplier's goods price is a question about a commercial
contract, not about data. Auto-removing those lines would be a guess that silently changes the
inventory. Flagging them puts the decision where it belongs.
