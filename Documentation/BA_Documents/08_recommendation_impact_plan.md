# 08. Recommendation Impact and Timeline Plan

> **Truth notice:** All projected impact numbers below are **estimates based on stated assumptions** computed by [`Python/03_build_impact_and_excel_data.py`](../../Python/03_build_impact_and_excel_data.py) and stored in `Data/recommendations_impact_summary.csv`. This is a learning project on a public Kaggle dataset; no real bank acted on these recommendations.
>
> **Non-overlapping scope rule:** Recommendations R1 (`> 500`), R2 (`100 to 500`), and R3 (`0 to 10`) are evaluated on **disjoint amount bands** so projected fraud value protected can be summed without double-counting (`10 to 50` and `50 to 100` bands are excluded). R4 (quietest 8 hours) overlaps across amount bands and is reported separately.

---

## Summary Table (Top 5 Recommendations)

| ID | Recommendation & Owner | Baseline (2-day data) | Low / Base / High Estimate (2-day) | First Signal | Confirm |
|---|---|---|---|---|---|
| **R1** | Risk-ranked priority queue for `500+` transactions (Fraud Operations Manager) | `30,682.65` (`34` frauds in `9,109` transactions; `268` checks/fraud) | `6,136.53` (`10.5%`) / `12,273.06` (`20.9%`) / `18,409.59` (`31.4%`) of total fraud value, **estimate** | `4–21` days | `7–42` days (`10`d Base) |
| **R2** | Step-up authentication for `100 to 500` band instead of blocking (Card Product Manager + Head of Risk) | `21,052.28` (`91` frauds in `47,290` transactions; incremental to R1) | `4,210.46` (`7.2%`) / `8,420.91` (`14.4%`) / `12,631.37` (`21.6%`) of total fraud value, **estimate** | `4–8` days | `7–16` days (`7`d Base) |
| **R3** | Automated velocity & exact-amount rules for `0 to 10` band + `99.99` pattern (Fraud Operations Manager) | `238` fraud cases (`449.31` value in `0–10`) + `27` frauds at `99.99` (`2,699.73`) | `47.6` / `95.2` / `142.8` fraud cases stopped in `0–10` (`89.86` / `179.72` / `269.59` value), **estimate** | `4` days | `7` days (1-week cycle) |
| **R4** | Tighter step-up checks in low-traffic windows once timestamps exist (Risk Analytics Team) | `99` frauds in `11,987` transactions (`0.826%` vs `0.138%` in other 40 hrs) | `20.6` / `41.3` / `61.9` cases (`1,448.36` / `2,896.71` / `4,345.07` value, **estimate**) | `4–7` days | `7–13` days (`7`d Base) |
| **R5–R7** | Real-attribute anomaly rules (R5), Weekly WBR dashboard (R6), Mandatory metadata capture (R7) (Risk Analytics + Data/IT) | `0%` real timestamp / card ID / merchant coverage in Kaggle extract | Enables root-cause velocity rules & true clock-time controls (non-monetary enabler) | `7` days post-deploy | `14–30` days |

---

## Detailed Recommendation Cards

### Card R1: Risk-Ranked Priority Queue for `500+` Transactions

| Field | Detail |
|---|---|
| **Recommendation** | Fraud Operations Manager implements a risk-ranked analyst queue (automated pre-scoring + step-up before manual review) for transactions above `500`. |
| **Problem it solves** | Finding 1 & Q6 threshold table: the `500+` band holds `52.4%` of total fraud value (`30,682.65`) across `34` frauds in `9,109` transactions (`0.373%` fraud rate, `267.9` checks per fraud found). |
| **Lever** | Prioritise high-value alerts by risk score and route lower-risk `500+` transactions to automated step-up instead of blanket manual review. |
| **Projected impact (Low / Base / High)** | **Low (20% catch):** `6,136.53` fraud value protected (`10.5%` of total fraud value; `6.8` cases), **estimate**.<br>**Base (40% catch):** `12,273.06` (`20.9%`; `13.6` cases), **estimate**.<br>**High (60% catch):** `18,409.59` (`31.4%`; `20.4` cases), **estimate**. Plus up to `~8,000+` manual reviews avoided vs blanket review of all `9,109` transactions (depending on scoring cutoff). |
| **How the estimate is calculated** | `500+ baseline fraud value (30,682.65) x assumed share stopped (20% / 40% / 60%)`. Pilot duration via two-proportion sample size (`80%` power, `95%` confidence, 50/50 split) divided by daily `500+` volume (`4,554.5 transactions/day`), floored at `7` days. |
| **Assumptions** | - `500+` transactions = `9,109` (`3.21%` of traffic), `34` frauds, `30,682.65` value *(from the data)*.<br>- Daily transaction volume = `141,863 transactions/day` *(assumption: dataset volume divided by its 2-day span; replace with the real daily volume in `Excel/Fraud_Risk_Workbook.xlsx`)*.<br>- Stop rates `20% / 40% / 60%` *(assumption, to be validated by pilot)*. |
| **Time to first signal** | `4–21` days (`5` days at Base `40%` stop rate) — directional fraud-rate and alert-queue SLA signal at half sample. |
| **Time to confirm** | `7–42` days (`10` days at Base `40%` stop rate; minimum `7` days to cover a full weekday/weekend cycle). |
| **Input metric (leading)** | Share of `500+` high-risk alerts reviewed within SLA (`>= 95%` target); manual reviews per fraud found (`<= 150` target vs `267.9` blanket baseline). |
| **Output metric (lagging)** | Fraud value rate in `500+` band (baseline `0.320%`, i.e. `30,682.65 / 9,588,727.20`) and overall fraud value rate (`0.233%`). |
| **How to validate** | 50/50 holdout pilot on `500+` transactions over at least `10` days (Base). Success: `>= 25%` fraud-value drop in treatment vs holdout with analyst reviews per fraud `< 150`. Stop rule: analyst queue backlog exceeds 24 hours or false-decline complaints exceed `0.5%`. |
| **Main risk** | Reviewing high-value genuine customers causes friction or card abandonment; mitigate by using frictionless step-up checks before hard declines. |

---

### Card R2: Step-Up Authentication for `100 to 500` Band (Incremental to R1)

| Field | Detail |
|---|---|
| **Recommendation** | Card Product Manager and Head of Risk deploy step-up authentication (e.g. OTP / app push) for suspicious `100 to 500` transactions instead of hard blocking. |
| **Problem it solves** | Finding 2: transactions above `100` hold `88.3%` of fraud value (`51,734.93`), with the `100 to 500` tier alone carrying `21,052.28` (`35.9%` of total fraud value, `91` frauds in `47,290` transactions, `0.192%` fraud rate). |
| **Lever** | Replace silent approval or blunt blocking in `100 to 500` with triggered step-up verification. |
| **Projected impact (Low / Base / High)** | **Low (20%):** `4,210.46` (`7.2%` of total fraud value; `18.2` cases), **estimate**.<br>**Base (40%):** `8,420.91` (`14.4%`; `36.4` cases), **estimate**.<br>**High (60%):** `12,631.37` (`21.6%`; `54.6` cases), **estimate**. |
| **How the estimate is calculated** | `100-500 fraud value (21,052.28) x assumed stop share (20% / 40% / 60%)`. Scoped strictly to `100 < Amount <= 500` so it does not double-count R1 (`> 500`). |
| **Assumptions** | - `100 to 500` = `47,290` transactions, `91` frauds, `21,052.28` value *(from the data)*.<br>- Daily tier volume = `23,645 transactions/day` *(from 2-day data; assumption, replace with real bank volume)*.<br>- Step-up catch share `20% / 40% / 60%` and customer completion >= `90%` *(assumptions, to be validated)*. |
| **Time to first signal** | `4–8` days (`4` days at Base `40%`). |
| **Time to confirm** | `7–16` days (`7` days at Base `40%`, floored at one 7-day weekly cycle). |
| **Input metric (leading)** | Step-up challenge rate (`%` of `100–500` transactions challenged) and challenge pass/completion rate (`>= 90%` target). |
| **Output metric (lagging)** | Fraud value rate in `100–500` band and legitimate customer checkout abandonment rate. |
| **How to validate** | A/B test on `100–500` risk-flagged traffic for `7–14` days. Success: net fraud value protected exceeds lost interchange/drop-off; stop rule: customer drop-off on challenged genuine transactions exceeds `3%`. |
| **Main risk** | Genuine cardholders abandon purchases if step-up triggers too often; mitigate by monitoring pass rates daily and tightening trigger score. |

---

### Card R3: Automated Velocity & Exact-Amount Rules for `0 to 10` Band (Card-Testing Pattern)

| Field | Detail |
|---|---|
| **Recommendation** | Fraud Operations Manager replaces manual review in `0 to 10` with automated velocity rules targeting repeated micro-charges (`1.00`, `0.00`) and known exact-amount clusters (`99.99`). |
| **Problem it solves** | Findings 3 & 4: `0 to 10` generates `50.3%` of fraud cases (`238` of `473`) for only `0.8%` of fraud value (`449.31`). Exactly `1.00` accounts for `105` frauds (`22.2%`), `0.00` for `25` (`5.3%`), and `99.99` for `27` (`5.7%`, `8.18%` fraud rate). |
| **Lever** | Automated velocity cap (e.g., >= `3` identical small charges on one card/device within 10 minutes) triggering instant step-up or block without analyst touch. |
| **Projected impact (Low / Base / High)** | **Low (20%):** `47.6` small-band fraud cases stopped (`89.86` direct value), **estimate**.<br>**Base (40%):** `95.2` cases (`179.72`), **estimate**.<br>**High (60%):** `142.8` cases (`269.59`), **estimate**. Operational value is avoiding `783` manual checks per fraud found (see SQL Q6 `Amount > 10` vs all transactions) and blocking stolen cards *before* they escalate to `500+` purchases. |
| **How the estimate is calculated** | `0-10 baseline fraud cases (238) and value (449.31) x assumed velocity stop share (20% / 40% / 60%)`. |
| **Assumptions** | - `0 to 10` = `99,821` transactions, `238` frauds, `449.31` value *(from the data)*.<br>- Repeated small amounts belong to multi-attempt card testing *(pattern in data; assumption, requires card ID to confirm)*.<br>- Catch share `20% / 40% / 60%` *(assumption, to be validated)*. |
| **Time to first signal** | `4` days (high daily volume of `~49,911` small-band transactions/day). |
| **Time to confirm** | `7` days (minimum 1 full weekly cycle to account for weekend shopping). |
| **Input metric (leading)** | Share of `<= 1.00` repeat-velocity bursts intercepted automatically (`>= 90%` target) and zero manual analyst queues opened below `10`. |
| **Output metric (lagging)** | Fraud count in `0 to 10` band and downstream `500+` fraud linked to previously tested cards (once card ID is logged). |
| **How to validate** | Shadow-mode run for `7` days logging would-be blocks, followed by `7`-day live A/B test. Stop rule: false-positive rate on genuine `1.00` card authorizations (e.g. parking/transit/app pre-auths) exceeds `0.2%`. |
| **Main risk** | Legitimate `1.00` or `0.00` card-on-file verifications get blocked; mitigate by requiring **repeat velocity** per card/merchant, never blocking single `1.00` charges. |

---

### Card R4: Low-Traffic Window Step-Up Monitoring (Post-Timestamp Capture)

| Field | Detail |
|---|---|
| **Recommendation** | Risk Analytics Team applies stricter automated step-up thresholds during low-traffic windows once wall-clock timestamps are captured. |
| **Problem it solves** | Finding 5: the 8 quietest elapsed hours (`4.2%` of traffic, `11,987` transactions) hold `20.9%` of fraud (`99` cases) at a `0.826%` fraud rate (`6.0x` the `0.138%` rate in the other 40 hours). |
| **Lever** | Lower risk-score threshold for step-up authentication during off-peak hours. |
| **Projected impact (Low / Base / High)** | **Low (25% gap closure toward `0.138%`):** `20.6` fraud cases / `1,448.36` value (`2.5%` of total fraud value), **estimate**.<br>**Base (50% gap closure):** `41.3` cases / `2,896.71` (`4.9%`), **estimate**.<br>**High (75% gap closure):** `61.9` cases / `4,345.07` (`7.4%`), **estimate**. |
| **How the estimate is calculated** | Excess frauds above baseline = `99 - (11,987 x 0.13763%) = 82.5` cases. Multiply by `25% / 50% / 75%` gap closure and average quiet-hour fraud amount (`7,183.75 / 99 = 72.56`? Wait: exact quiet-hour fraud value from `Data/fraud_by_elapsed_hour.csv` for hours `[2,3,4,5,26,27,28,29]` = `6,951.92`, so `6,951.92 / 99 = 70.22` -> `20.6 * 70.22 = 1,448.36`, `41.3 * 70.22 = 2,896.71`, `61.9 * 70.22 = 4,345.07`). |
| **Assumptions** | - Quietest 8 hours = `11,987` transactions, `99` frauds, `6,951.92` value *(from the data)*.<br>- Repeating 24-hour cycle corresponds to actual off-peak hours *(assumption, to be validated with real timestamps)*. |
| **Time to first signal** | `4–7` days. |
| **Time to confirm** | `7–13` days (`7` days Base). |
| **Input metric (leading)** | Share of off-peak alerts handled via automated step-up (`>= 95%` target). |
| **Output metric (lagging)** | Off-peak fraud rate (`0.826%` baseline) vs peak fraud rate (`0.138%`). |
| **How to validate** | Confirm 24-hour off-peak pattern on 14 days of wall-clock timestamp data before enabling rules; then 14-day holdout test. Stop rule: international/traveling cardholder false declines > `1%`. |
| **Main risk** | `Time` in Kaggle is elapsed seconds, not verified clock time; mitigate by making real timestamp ingestion a prerequisite gate. |

---

### Cards R5–R7: Enablers (Analytics, WBR Cadence, and Data Instrumentation)

| ID | Recommendation & Owner | Problem Solved | Lever | Estimated Effect & Timeline | Validation & Risk |
|---|---|---|---|---|---|
| **R5** | Test anomaly rules on real business attributes behind `V17`, `V14`, `V12` (Risk Analytics Team) | `V17` (`-0.313`), `V14` (`-0.293`), `V12` (`-0.251`) separate fraud statistically but are anonymised PCA features. | Map raw transaction features (MCC, velocity, geo-mismatch) to precision-recall baseline model. | Enables interpretable rules; avoids black-box analyst overrides. Signal in `14` days post-logging; confirm in `30` days. | Shadow-score precision at `5%` recall vs rule engine. Risk: overfitting on 2-day sample; validate out-of-time. |
| **R6** | Weekly KPI & WBR dashboard tracking fraud rate, fraud value rate, and `500+` concentration (Risk Analytics Team) | Accuracy (`99.83%`) and raw totals hide losses. | Standardised Monday WBR deck + Power BI refresh (`09_metrics_and_wbr_view.md`). | Zero direct loss reduction alone; cuts time-to-detect rate spikes from ad-hoc to `< 7` days. | Compare dashboard cards vs SQL/Python reconciliation (`100%` match required). Risk: stale refresh; add automated SLA check. |
| **R7** | Capture real timestamp, card/account ID, merchant category, channel, and transaction ID (Data / IT Team) | Current extract lacks who, where, when, and cost fields. | Schema upgrade in payment gateway & warehouse ETL. | Unlocks velocity rules (R3), time-of-day rules (R4), and true cost/ROI tracking (`>= 99%` completeness target). | Data quality audit over first `7` days after release. Risk: latency on auth path; log asynchronously for analytics. |
