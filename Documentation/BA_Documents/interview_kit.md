# Interview Kit — Fraud Radar (Card Fraud Risk Analysis)

> **Truth note:** Public ULB Kaggle dataset (September 2013, `283,726` cleaned transactions over about `2` elapsed days). Every impact figure is an **estimate / projection**, not a real bank result.

---

## 1. 30-Second and 60-Second Spoken Pitches

- **30-second pitch:** "In card payments, blanket manual review wastes analyst time while headline accuracy hides losses. I analysed 283,726 cleaned public Kaggle transactions in Python, SQL, Excel, and Power BI. Half of all fraud money sits above 500 in just 3.2% of traffic, while half of fraud cases are tiny 0 to 10 payments. I built a tiered plan—risk-ranked review above 500, step-up checks for 100 to 500, and velocity rules below 10—that could protect an estimated 20,874 amount units over two days at 40% stopped, testable in a 10-day 50/50 split pilot."
- **60-second pitch:** "In card payments, checking every high-value alert wastes analyst hours because fraud is rare while headline accuracy hides real losses. I analysed 283,726 cleaned public Kaggle transactions spanning about two days using Python, structured queries, Excel, and Power BI. Two findings drive the plan. Half of all fraud cases are tiny payments worth under one percent of total fraud money, often clustering at exact small amounts. Meanwhile, 52.4% of all fraud money sits above 500 in just three percent of traffic. I recommend reviewing payments above five hundred in risk order, adding customer verification for mid-sized payments, and automating rules for tiny repeated charges. Stopping 40% across these separate tiers could protect an estimated 20,874 amount units over two days. We would confirm this in a ten-day split holdout test while monitoring genuine customer drop-off."

---

## 2. Two-Minute Story (No Notes)

1. **Problem:** Card fraud is rare (`473` cases out of `283,726` cleaned transactions = `0.167%`), yet it causes `58,591.39` in total fraud loss (`0.233%` fraud value rate). A model predicting "legitimate" every time gets `99.83%` accuracy while catching zero fraud.
2. **Approach:** I deduplicated `284,807` raw rows down to `283,726` (`1,081` exact duplicates removed, `19` frauds), validated `Time` is elapsed seconds (`0–172,792`) rather than clock hours, built a star-mart SQL pipeline (`SQL/00`–`10` tested in SQLite), and built `Excel/Fraud_Risk_Workbook.xlsx` plus a 3-page Power BI `.pbix`.
3. **Key Findings:** The `500+` band holds `52.4%` of fraud money (`30,682.65`, `34` cases) in `3.2%` of traffic (`268` reviews per fraud if unranked). Meanwhile, `0 to 10` holds `50.3%` of fraud cases (`238`) for `0.8%` of value (`449.31`), with `105` cases at exact `1.00` and `27` at `99.99` (`8.18%` rate). Quiet hours (`8` lowest-volume elapsed hours) run at `0.826%` vs `0.138%`.
4. **Recommendation & Pilot:** R1 risk-ranked `500+` queue (`12,273.06` Base est.), R2 one-time passcode step-up for `100–500` (`8,420.91` Base est.), and R3 velocity rules for `0–10` (`179.72` Base est.). Together (`20,873.69` Base est. over 2 days), tested in a `50/50` holdout pilot (`4–5` days first sign, `7–10` days Base confirm, `42` days Low worst-case, assuming `141,863` transactions/day).

---

## 3. Ten-Minute Walkthrough Outline (9 Headings)

1. **Business Problem & Success Metrics** — Why `99.83%` accuracy fails and why fraud rate + fraud value rate + reviews per fraud matter.
2. **Data Audit & Deduplication** — Removing `1,081` exact 31-column duplicates; verifying zero nulls and `Time` as elapsed seconds.
3. **Tool Architecture** — Python (`283,726` rows), MySQL 8 SQL tested in SQLite, Excel summary calculator, Power BI.
4. **High-Value Tail (`500+` Band)** — `52.4%` of fraud value in `3.2%` of traffic; why unranked review fails (`268:1`).
5. **Micro-Fraud & Exact-Amount Spikes** — `0–10` (`50.3%` of cases, `1.00`, `0.00`) and `99.99` (`8.18%` rate).
6. **Quiet-Hour Pattern & Missing Fields** — `0.826%` vs `0.138%` across elapsed hours; missing clock time & card ID.
7. **Tiered Recommendations (R1–R3 + R4/R7)** — Non-overlapping bands, Low/Base/High estimates, and WBR guardrails.
8. **Excel Calculator & Power BI Walkthrough** — `Start_Here`, `Impact_Calculator`, `WBR_View`, `Checks` (`14/14` PASS), and Page 2 visuals.
9. **Holdout Pilot Design & Limitations** — `50/50` split test, genuine drop-off `<3%` stop rule, and `141,863/day` volume assumption.

---

## 4. Concepts in Plain Words (One-Page Quick Reference)

- **Fraud rate vs fraud value rate:** How often fraud happens (`0.167%` of transactions) vs how much money is lost (`0.233%` of total value).
- **A likely range (the 95% Wilson range):** A realistic low-to-high band for a rate when a group has few fraud cases (e.g., `500+` has `34` cases: `0.373%`, likely range `0.267%` to `0.521%`).
- **Step-up verification (OTP):** Asking the buyer for a one-time passcode on medium-risk `100–500` payments instead of hard-blocking them.
- **50/50 holdout pilot:** Splitting live traffic randomly into control (existing rules) and treatment (new queue/step-up) to measure real lift and false-positive drop-off.
- **WBR (Weekly Business Review):** Weekly table comparing current week, prior week, and baseline using input metrics (review capacity, step-up pass rate) and output metrics (fraud loss, customer drop-off).

---

## 5. Recommendation Summary Table

| ID | Recommendation & Owner | Low / Base / High Estimate (2-Day Protected Value) | First Signal / Confirm |
|---|---|---|---|
| **R1** | Risk-ranked queue for `500+` (Fraud Operations Manager) | `6,136.53 / 12,273.06 / 18,409.59` (`20/40/60%` stopped) | `4–21d` (`5d` Base) / `7–42d` (`10d` Base) |
| **R2** | OTP step-up for `100–500` (Card Product Manager) | `4,210.46 / 8,420.91 / 12,631.37` (`20/40/60%` stopped) | `4–8d` (`4d` Base) / `7–16d` (`7d` Base) |
| **R3** | Automated velocity rules for `0–10` & `99.99` (Fraud Ops) | `89.86 / 179.72 / 269.59` (`47.6 / 95.2 / 142.8` cases) | `4d` / `7d` (1-week cycle) |
| **R1–R3** | Combined non-overlapping tiers (`50–100` & `10–50` excluded) | `10,436.85 / 20,873.69 / 31,310.55` | `4–5d` / `7–10d` Base (`42d` Low) |

---

## 6. Tool & Method Questions (Python vs SQL vs Excel vs BI)

- **Why Python AND SQL?** Python (`02`–`03`) cleans `284,807` rows, removes `1,081` duplicates, and runs Wilson ranges; SQL (`00`–`10`) mirrors warehouse star-mart tables and `LAG()` WBR queries.
- **Why Excel if `283,726` rows fit under `1,048,576`?** Formulas and PivotTables on `283,726` rows are slow, so Excel holds aggregated tables (`Data_*`) and runs the live `Impact_Calculator`, `WBR_View`, and `Checks`.
- **Why no ML classifier yet?** Without `card_id`, `merchant_id`, or `timestamp`, anonymised `V1`–`V28` PCA features lack operational explainability; threshold tiers solve the immediate review-line decision first.

---

## 7. Code & File Walkthrough

- `Python/02_statistical_and_threshold_analysis.py` — Deduplication audit, Wilson ranges, and threshold tables.
- `Python/03_build_impact_and_excel_data.py` — Tiered R1–R4 impact calculations and `two_proportion_days()` pilot estimates.
- `Python/04_build_fraud_excel.py` & `Excel/Fraud_Risk_Workbook.xlsx` — `18` sheets (`Start_Here`, `Impact_Calculator`, `WBR_View`, `Exceptions`, `Pilot_Scorecard`, `Checks` `14/14` PASS).
- `Python/05_run_sql_pipeline_sqlite.py` & `SQL/00`–`10` — Executes the MySQL 8 analytical pipeline locally in SQLite.
- `Python/verify_numbers.py` — Runs `44/44` automated number checks against source data.

---

## 8. Dashboard & Image Walkthrough

- [`Images/10_quiet_hours_fraud_rate.png`](../../Images/10_quiet_hours_fraud_rate.png) — Dual-axis chart across `48` elapsed hours highlighting the `8` quietest hours (`0.826%` vs `0.138%` fraud rate).
- [`Images/11_card_testing_amounts.png`](../../Images/11_card_testing_amounts.png) — Compares fraud vs genuine shares at exact `1.00` (`22.2%` vs `4.8%`), `0.00` (`5.3%` vs `0.6%`), and `99.99` (`5.7%` vs `0.1%`).
- [`Images/dashboard_page2.png`](../../Images/dashboard_page2.png) — Power BI Fraud Analysis page showing elapsed-hour peaks (`1.335%–1.556%`), frequency vs value (`50%` cases vs `52%` value), and top `10` frauds (`2,125.87` max).
- [`Images/dashboard_page1.png`](../../Images/dashboard_page1.png) — Snapshot of `284K` transactions and `473` frauds; *note: currently out of date (still shows Page 2 charts with slicers active) and queued for re-export.*

---

## 9. Ten Likely Interview Q&As (5 Technical + 5 Business)

**Technical**
1. *Why did you remove `1,081` duplicates instead of keeping all `284,807` rows?* Exact 31-column matches (including `Time` and `V1`–`V28`) double-count identical events (`19` frauds); removing them prevents inflated rates.
2. *Why use a 95% Wilson range instead of a standard normal interval?* When fraud counts are small (`34` in `500+`, `27` at `99.99`), standard intervals can go below `0%` or understate uncertainty; Wilson stays bounded in `[0, 1]`.
3. *Why can R1, R2, and R3 estimates be added together?* They cover strictly disjoint amount intervals: `Amount > 500`, `100 < Amount <= 500`, and `Amount <= 10`. (`R4` overlaps by time and is kept separate.)
4. *How did you verify MySQL 8 SQL without a live MySQL server?* `Python/05_run_sql_pipeline_sqlite.py` runs adapted SQLite equivalents of `00`–`10` and `verify_numbers.py` cross-checks `44` outputs.
5. *How are the pilot day counts calculated?* `two_proportion_days()` uses an assumed `141,863` transactions/day (`283,726 / 2`) scaled by each band's traffic share in a `50/50` split with a `7`-day floor.

**Business**
6. *Why not just block all `500+` transactions?* Blocking `9,109` payments to catch `34` frauds creates massive genuine-buyer friction; risk-ranked review targets the highest-risk subset first.
7. *Why recommend step-up OTP on `100–500` instead of manual review?* `47,290` payments over 2 days is too large for manual review; OTP lets genuine buyers pass in seconds while deterring fraud.
8. *How do you protect customer experience during the pilot?* Track step-up pass rate (`>=90%` target) and genuine drop-off (`<3%` stop rule) on `Pilot_Scorecard`.
9. *What is the biggest gap in the dataset?* No real clock timestamps (`Time` is elapsed seconds), no `card_id`, no `merchant_id`, and no per-review cost (`5.00` is an editable assumption).
10. *What would you build next if given live bank data?* Ingest real timestamps and card/merchant IDs (`R7`) to enable true off-peak rules (`R4`) and velocity counters (`R3`).

---

## 10. Three STAR Stories

1. **Separating Volume from Value (Finding 1 & 2):** *Situation:* Headline accuracy (`99.83%`) and total fraud count (`473`) masked where money was actually lost. *Task:* Identify where manual review creates the best return. *Action:* Segmented `283,726` cleaned transactions into 5 amount bands in Python and SQL (`Data_Amount_Band`). *Result (estimate):* Showed `500+` holds `52.4%` of fraud money (`30,682.65`) while `0–10` holds `50.3%` of cases (`238`), shaping a tiered R1–R3 plan (`20,873.69` Base 2-day estimate).
2. **Spotting Exact-Amount Micro-Fraud & Elapsed-Time Limits (Finding 2 & 4):** *Situation:* Raw hourly spikes looked like late-night clock fraud. *Task:* Verify whether `Time` represented real clock hours. *Action:* Audited `Time` range (`0–172,792` seconds = `48` elapsed hours) and exact amounts (`1.00`, `0.00`, `99.99`). *Result:* Prevented false clock-time claims in docs and isolated `99.99` (`8.18%` rate) and quiet elapsed hours (`0.826%`) as R4/R7 targets once timestamps are logged.
3. **End-to-End Reconciliation (`verify_numbers.py` + Excel `Checks`):** *Situation:* Numbers across Python, SQL, Excel, and docs can drift after edits. *Task:* Guarantee every number matches source data. *Action:* Built `Python/verify_numbers.py` (`44` checks) and `Excel` `Checks` sheet (`14` formula checks) recalculated via Excel COM. *Result:* `44/44` Python checks and `14/14` Excel checks pass with `0` formula errors.

---

## 11. Numbers to Memorise (8 Numbers)

1. **`283,726`** cleaned transactions (`473` frauds, `0.167%` fraud rate)
2. **`58,591.39`** total fraud value (`0.233%` fraud value rate)
3. **`52.4%`** of fraud value (`30,682.65`) in `500+` (`3.2%` of traffic, `34` frauds)
4. **`50.3%`** of fraud cases (`238`) in `0–10` (`0.8%` of value = `449.31`)
5. **`8.18%`** fraud rate at exact `99.99` (`27` of `330` transactions)
6. **`0.826%`** vs `0.138%` fraud rate in the `8` quietest elapsed hours
7. **`20,873.69`** combined R1–R3 Base 2-day protected value (estimate, `40%` stopped)
8. **`7–10` days** Base pilot confirmation (`42` days worst-case Low, `141,863/day` assumption)

---

## 12. Honest Weak Spots & BI Transfer Line

- **Honest weak spots:** Only `2` elapsed days of anonymised `V1`–`V28` data (`2013` Kaggle dataset); no `card_id`, `merchant_id`, clock timestamps, or real review cost; `Images/dashboard_page1.png` needs re-export with slicers cleared.
- **Tableau / QuickSight transfer line:** "The star-mart tables in `SQL/` and `Data/sql_results/` already separate facts and dimensions (`Amount_Band`, `Elapsed_Hour`, `Transaction_Type`), so migrating the 3-page Power BI model to Tableau or QuickSight only requires pointing the same calculated measures (`Fraud Rate %`, `Fraud Value Rate %`) at those clean summary tables."
