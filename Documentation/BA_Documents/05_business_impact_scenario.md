# 05. Business Impact Scenario (Illustrative Estimates)

> This is a **what-if estimate based on stated assumptions**, not a forecast or realized bank result. Full recommendation cards and pilot validation designs are in [`08_recommendation_impact_plan.md`](08_recommendation_impact_plan.md), and the live what-if & review-cost model is in `Excel/Fraud_Risk_Workbook.xlsx` (`Impact_Calculator` sheet).

## Facts from the data
- Total fraud value across the 2-day window (`283,726` transactions, `473` frauds): **58,591.39**.
- **R1 (`500+` band):** `9,109` transactions (`3.2%`), `34` frauds (`0.373%`, ~1 fraud per 268 checks), **30,682.65** fraud value (`52.4%`).
- **R2 (`100 to 500` band, incremental to R1):** `47,290` transactions (`16.7%`), `91` frauds (`0.192%`), **21,052.28** fraud value (`35.9%`).
- **R3 (`0 to 10` band):** `99,821` transactions (`35.2%`), `238` frauds (`0.238%`), **449.31** fraud value (`0.8%`), including `105` frauds at `1.00` and `25` at `0.00`.

## Why blanket manual review fails
Reviewing every `500+` transaction means **9,109 checks to find 34 frauds** (`268` checks per fraud found; `99.6%` genuine customers). Lowering the blanket threshold to `> 100` flags `56,399` transactions (`451` checks per fraud). That is why R1 uses a **risk-ranked queue**, R2 uses **low-friction step-up authentication**, and R3 uses **automated velocity rules**.

## Estimated Fraud Value Protected (2-day window, Non-Overlapping Tiers)

Computed by [`Python/03_build_impact_and_excel_data.py`](../../Python/03_build_impact_and_excel_data.py):

| Tier | Baseline Fraud Value | Low (`20%` est.) | Base (`40%` est.) | High (`60%` est.) |
|---|---:|---:|---:|---:|
| **R1: `500+` risk-ranked queue** | `30,682.65` | `6,136.53` (`10.5%`) | `12,273.06` (`20.9%`) | `18,409.59` (`31.4%`) |
| **R2: `100 to 500` step-up auth** | `21,052.28` | `4,210.46` (`7.2%`) | `8,420.91` (`14.4%`) | `12,631.37` (`21.6%`) |
| **R3: `0 to 10` velocity rules** | `449.31` | `89.86` (`0.2%`) | `179.72` (`0.3%`) | `269.59` (`0.5%`) |
| **Combined R1 + R2 + R3 (estimate; disjoint tiers, `50–100` & `10–50` excluded)** | `52,184.24` | `10,436.85` (`17.8%`) | `20,873.69` (`35.6%`) | `31,310.55` (`53.4%`) |

*(Note: R4 quietest-8-hours check overlaps across amount bands and is reported separately in `08_recommendation_impact_plan.md`: estimated `1,448.36 / 2,896.71 / 4,345.07` under `25% / 50% / 75%` gap closure.)*

## Cost & Pilot Framing for Interviews
- **Review-Cost vs Fraud-Loss Trade-off:** Because Kaggle has no review cost or recovery table, `Excel/Fraud_Risk_Workbook.xlsx` lets leadership enter their real daily volume, review cost, and recovery rate to test which cutoff (`>10` to `>500`) maximizes net benefit.
- **How to state it in an interview:** *"I estimated that if a risk-ranked queue above 500 and step-up authentication for 100–500 stopped 40% of fraud value in those tiers, it would protect about 20,694 (plus 180 in 0–10 velocity) over a two-day window, and I designed a 10-day 50/50 holdout pilot to confirm it."*
