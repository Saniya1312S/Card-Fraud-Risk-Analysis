# Interview Kit — Fraud Radar: Pilot-Ready Risk Monitoring and Review-Cost Optimisation

> **Real-world analogy:** Fraud monitoring works like an operations triage funnel—transaction -> rule check -> analyst review queue -> customer step-up decision -> chargeback feedback—where every alert carries a real review cost and customer-friction trade-off.
>
> **BI tool transferability:** The metric layer, DAX logic, and visual layout in this project transfer directly to Tableau or QuickSight (this repo implements Power BI and Excel).

---

## 1. 60-Second Spoken Pitch

> In card payments, blanket manual review wastes analyst hours because fraud is rare (`0.167%`) while overall accuracy (`99.83%`) hides `58,591.39` in losses. I analysed `283,726` cleaned public Kaggle transactions (`473` fraud cases) over about two days using Python, MySQL 8 SQL tested locally in SQLite, Excel, and Power BI. Two findings drive the plan: half of all fraud cases (`238`) are tiny payments of `10` or less (`0.8%` of fraud money, with `105` at exact `1.00`), while `52.4%` of fraud money (`30,682.65`) sits above `500` in just `3.2%` of traffic (`9,109` payments). I recommend reviewing `500+` payments in risk order (`R1`), adding a verification check for `100 to 500` (`R2`), and automating rules for `0 to 10` (`R3`). Stopping `40%` across these separate bands could protect an estimated `20,874` amount units (`35.6%`) over two days. We would confirm this in a `10`-day `50/50` holdout pilot.

---

## 2. Two-Minute Explanation Script (No Notes)

1. **Business problem:** Fraud occurs in only `0.167%` of card transactions (`473` of `283,726`), so overall accuracy (`99.83%`) hides losses while blanket manual review overwhelms analysts (`268` reviews per fraud even above `500`).
2. **Data & validation:** I audited `284,807` ULB Kaggle rows, removed `1,081` exact 31-column duplicates (`19` frauds) leaving `283,726` cleaned rows, and verified `0` nulls and `0` negative amounts in Python and SQL (`SQL/03_validate_load.sql`, `Python/verify_numbers.py`).
3. **Three key findings:** (1) `500+` holds `52.4%` of fraud value (`30,682.65`) in `3.2%` of traffic (`9,109` tx); (2) `0 to 10` generates `50.3%` of fraud cases (`238`) for `0.8%` of value (`22.2%` at `1.00`, fitting card testing); (3) the 8 quietest elapsed hours (`4.2%` of traffic) hold `20.9%` of fraud (`0.826%` vs `0.138%`), though elapsed seconds cannot confirm clock time.
4. **Recommendation, estimate & pilot:** I proposed a risk-ranked queue above `500` (`R1`), step-up authentication for `100 to 500` (`R2`), and automated velocity rules below `10` (`R3`). I estimated that stopping `20% / 40% / 60%` across these non-overlapping bands would protect an estimated `10,437 / 20,874 / 31,311` over 2 days, and designed a `10`-day 50/50 holdout pilot (`80%` power at dataset's `141,863` tx/day span-derived volume) with a `0.5%` false-decline stop rule.
5. **Next step:** Capture real clock timestamps, card IDs, merchant codes, and analyst review costs (`R7`) to calibrate net benefit in `Excel/Fraud_Risk_Workbook.xlsx`.

---

## 3. Concepts in Plain Words (One-Page Quick Reference)

- **95% Wilson confidence range:** A safe low-to-high band around a small group's rate. For `500+` (`34` frauds in `9,109` payments = `0.373%`), the range is `0.27%` to `0.52%`, which sits clearly above the rest (`0.16%`).
- **What a pilot is:** A live `50/50` split test where half of flagged traffic gets the new rule (`R1`–`R3`) and half follows current rules so we measure real impact safely.
- **First sign vs confirmed:** "First sign" (`4–5` days) is when early directional differences appear; "confirmed" (`7–10` days at `141,863` tx/day assumption) is when enough volume has accumulated to trust the comparison.
- **Why estimates, not results:** This is a 2-day public Kaggle dataset with no live bank deployment, so every dollar-unit figure is a labelled projection pending real review cost and pilot data.

---

## 4. Three STAR Stories

### Story A — Dive Deep (Elapsed Time & Accuracy Trap)
- **Situation:** Initial reports showed `99.83%` accuracy and sharp spikes in two 6-hour periods (`0.520%` vs `0.076%`), risking false conclusions about "nighttime fraud".
- **Task:** Verify whether the time-window spike was a denominator quirk or real risk, without overclaiming clock time.
- **Action:** Checked `Time` bounds (`0–172,792` seconds elapsed) in `SQL/08_dive_deep.sql` and selected the 8 quietest hours strictly by volume (`Python/02_statistical_and_threshold_analysis.py`), comparing fraud count and rate against the other 40 hours.
- **Result (Proposed):** Confirmed fraud arrival stays steady while genuine traffic drops (`0.826%` vs `0.138%`), documented the `99.83%` accuracy trap in `dive_deep_log.md`, and gated time-of-day rules behind real timestamp ingestion (`R7`).

### Story B — Bias for Action (Threshold Cost-Benefit & Exception Rules)
- **Situation:** Stakeholders lacked a clear rule on where to draw the manual review line because Kaggle lacks review cost data.
- **Task:** Turn `SQL Q6` (`>10` to `>500`) into an actionable review policy and same-day exception alerting.
- **Action:** Built the **Review-Cost vs Fraud-Loss Threshold Calculator** in `Excel/Fraud_Risk_Workbook.xlsx` with editable blue assumptions (`daily volume`, `review cost`, `post-catch recoverable share`), plus `SQL/07_exceptions.sql` and `Pilot_Scorecard`.
- **Result (Estimated):** Showed blanket review at `5.00`/alert loses money across all thresholds, justifying a risk-ranked `500+` queue (`R1`, estimated `12,273.06` protected at `40%`) and automated `0–10` velocity rules (`R3`).

### Story C — Ownership of Data Accuracy (Reconciliation & Independent Verification)
- **Situation:** Metrics lived across Python, MySQL 8 SQL, Excel, and Power BI, creating drift risk.
- **Task:** Guarantee every headline number reconciles end-to-end.
- **Action:** Built `Python/verify_numbers.py` recomputing `44` checks directly from `Data/fraud_cleaned.csv`, `SQL/10_data_health.sql` (`4/4 PASS`), and a `14`-test Excel `Checks` sheet (`ALL PASS`).
- **Result:** Caught and documented that `Images/dashboard_page1.png` showed charts stored on Page 2 of `.pbix` `Report/Layout`, flagging the manual re-export cleanly.

---

## 3. Five Likely SQL Questions (with Repo References)

1. **Q: How did you validate the raw load and de-duplication?**
   - **A:** `SQL/03_validate_load.sql` checks row count (`283,726`), fraud count (`473`), nulls (`0`), min amount (`>= 0`), and max `Time` (`172,792`s); `SQL/04_clean_staging.sql` documents the `1,081` exact 31-column duplicates (`19` frauds) removed in Python.
2. **Q: How did you join facts and dimensions?**
   - **A:** `SQL/05_build_mart.sql` joins `stg_transactions` to `dim_amount_band` (with `control_tier`) and `dim_time_period` (`period_order`) to build `fact_transactions`.
3. **Q: Show a window function used for monitoring.**
   - **A:** `SQL/06_wbr_metrics.sql` uses `LAG(fraud_rate_pct) OVER (ORDER BY period_order)` for period-over-period change and `AVG(...) OVER (ROWS BETWEEN 3 PRECEDING AND CURRENT ROW)` for a trailing 4-window average.
4. **Q: How did you quantify review workload across thresholds?**
   - **A:** `SQL/fraud_risk_analysis.sql` (`Q6`) `CROSS JOIN`s a 5-threshold CTE (`10, 50, 100, 200, 500`) against `v_tx` to compute `transactions_flagged`, `pct_of_fraud_value_covered`, and `flagged_per_fraud_found` (`268` at `>500`).
5. **Q: How did you catch the quiet-hours pattern in SQL without cherry-picking?**
   - **A:** `SQL/fraud_risk_analysis.sql` (`Q8`) aggregates by `FLOOR(time_sec / 3600)` and uses `RANK() OVER (ORDER BY transactions)` to pick the 8 lowest-volume hours solely by traffic (`0.826%` vs `0.138%`).

---

## 4. Resume Bullets & Honest Limitation

- **Resume bullets:**
  - Analyzed `283,726` card transactions (`473` frauds) in Python, MySQL 8, Excel, and Power BI, showing `500+` transactions carry `52.4%` of fraud value (`30,682.65`) while `0 to 10` holds `50.3%` of cases (`238`) including `22.2%` at `1.00`.
  - Built a SQL ETL/WBR/exception pipeline (`10` scripts) and an Excel Review-Cost vs Fraud-Loss Threshold Calculator, estimating that non-overlapping tiered controls (`500+` queue, `100–500` step-up, `0–10` velocity) could protect `20,874` (`35.6%` of baseline fraud value) under a `40%` catch assumption.
  - Designed a `10`-day 50/50 holdout `Pilot_Scorecard` and `14`-test Excel reconciliation suite (`33/33` `verify_numbers.py` checks passing) separating leading input controls (`reviews/fraud`, `step-up pass rate`) from output risk KPIs.
- **Honest limitation:** This is a public `2`-day Kaggle dataset (`V1`–`V28` anonymised PCA features) with no real clock time, card ID, merchant, or analyst cost fields, and no live pilot has been run yet; all financial and duration figures in `Impact_Calculator` are labelled estimates based on editable assumptions.
