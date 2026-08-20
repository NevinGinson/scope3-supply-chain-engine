# Calculation Method

## The hierarchy

Applied per row, highest available wins.

| Priority | Method | Condition | Formula |
|---|---|---|---|
| 1 | Supplier-specific | supplier reported emissions **and they pass validation** | reported value |
| 2 | Activity-based | physical quantity + resolved unit + matching activity factor | quantity × factor |
| 3 | Spend-based | spend + currency + category mapping | (spend → USD 2022) × EPA factor |
| 4 | Unresolved | none of the above | none — counted and reported |

Unresolved rows are an **output**, not a silent drop. A pipeline that quietly discards rows it
cannot handle is worse than one that admits the gap.

## Spend-based, in full

```
spend_usd_2022 = spend_raw × fx_rate(currency, year) × us_deflator(price_year → 2022)
emissions      = spend_usd_2022 × epa_factor(naics)
```

EPA v1.3 factors are quoted at **purchaser price with margins**, so they are applied to the
invoiced amount rather than an ex-works price. The deflation step matters: spend booked in 2024
EUR must be both FX-converted and CPI-deflated to 2022 USD, or the total is biased upward.

## Activity-based

```
emissions = activity_quantity_in_canonical_unit × defra_factor
```

Canonical units: `tonne`, `tonne.km`, `passenger.km`, `room.night`, `kWh`, `litre`. Where a
freight row gives mass and distance instead of tonne.km, the engine derives it:
`tonne.km = mass_in_tonnes × distance_in_km`.

## Validating "primary" data

A supplier-reported figure is not automatically better than a well-matched factor. The engine
rejects a reported value that implies an implausible intensity:

- **ceiling: 20 kg CO₂e per USD** — EPA's most intensive commodity (cement) is 3.92, so anything
  above 20 is a unit error or a typo, not data
- **floor: 0.0001 kg CO₂e per USD**
- negative reported values are rejected

A rejected row falls through to the next method, and the rejection is written into
`calculation_note` so the decision is visible.

## Dimensional integrity

A `kg CO₂e/tonne.km` factor is never multiplied by a dollar amount. If the activity unit is wrong
for the Scope 3 category and only an activity factor is matched, the row is marked **unresolved**
rather than producing a plausible-looking number that is dimensionally meaningless.

## Valid units per category

| Category | Accepted activity units |
|---|---|
| 3 Fuel & energy upstream | kWh, litre |
| 4 Upstream transport | tonne.km |
| 5 Waste | tonne |
| 6 Business travel | passenger.km, room.night |
| 7 Employee commuting | passenger.km |
| 9 Downstream transport | tonne.km |
| 11 Use of sold products | kWh |
| 12 End-of-life | tonne |
