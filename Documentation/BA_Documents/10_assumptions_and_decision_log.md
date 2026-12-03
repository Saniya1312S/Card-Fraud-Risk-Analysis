# 10. Assumptions and Decision Log

Every analytical choice and business assumption in this repository is logged here with its rationale so reviewers can audit or challenge any step.

---

## 1. Data & Analytical Decisions

| ID | Decision | Alternative Considered | Reason for Choice | Status |
|---|---|---|---|---|
| **D1** | Removed `1,081` exact duplicate rows across all 31 columns (including `Time` and `V1`–`V28`), reducing rows from `284,807` to `283,726` (`492` -> `473` frauds). | Keep all rows | Exact match on 28 continuous PCA features and timestamp is virtually impossible for genuine separate swipes; keeping them would double-count 19 frauds. | Confirmed in `fraud_cleaned.csv` |
| **D2** | Kept `0.00` amount rows (`1,808` transactions, `25` frauds) rather than dropping zero-dollar authorizations. | Drop `Amount = 0` | `0.00` transactions are `1.38%` fraud (`5.3%` of all frauds) and indicate likely card-validity probes. | Confirmed in SQL Q9 |
| **D3** | Used right-closed amount bands (`<= 10`, `10 to 50`, `50 to 100`, `100 to 500`, `500+`) consistently in Python (`pd.cut`), SQL (`v_tx`), and Power BI. | Equal-width or quantile bins | Business stakeholders think in round currency thresholds (`10`, `50`, `100`, `500`), making review policies easy to explain. | Verified across Python/SQL/Power BI |
| **D4** | Reported `Time` strictly as **elapsed hours/periods** (`0 to 6 hrs` .. `42 to 48 hrs`), never as "night" or "day". | Label low-volume hours as "night" | `Time` is seconds from first transaction, with no timezone or calendar timestamp. | Enforced across all docs |
| **D5** | Selected the 8 quietest hours (`[2,3,4,5,26,27,28,29]`) strictly by lowest transaction volume, not highest fraud rate. | Pick hours with highest fraud rate | Prevents cherry-picking and cleanly tests whether fraud stays constant when genuine traffic drops. | Verified in `02_statistical_and_threshold_analysis.py` |
| **D6** | Used median (`9.82` fraud vs `22.00` legit) alongside mean (`123.87` vs `88.41`) and 95% Wilson confidence ranges for small groups. | Mean only | Transaction amounts are heavily right-skewed; mean alone hides that most frauds are tiny. | Verified in `statistical_appendix.md` |
| **D7** | Evaluated R1 (`> 500`), R2 (`100 to 500`), and R3 (`0 to 10`) on **non-overlapping** amount bands for impact summation. | Sum overlapping `> 100` and `> 500` scenarios | Overlapping bands would double-count `30,682.65` of `500+` fraud value. | Enforced in `03_build_impact_and_excel_data.py` |
| **D8** | Left `Transaction_Type` slicer off the Power BI Overview page. | Add `Transaction_Type` slicer | Filtering to "Fraud" forces `Fraud Rate % = 100%`, confusing executive readers. | Documented in `PowerBI/DAX_Measures.md` |

---

## 2. Business Assumptions (To Be Validated With a Bank)

| ID | Assumption | Default Used in Workbook / Docs | Why Needed | How to Validate |
|---|---|---|---|---|
| **A1** | Daily transaction volume | `141,863 transactions/day` *(assumption: dataset volume divided by its 2-day span; replace with the real daily volume)* | Scales 2-day window to daily review workload and pilot duration (`Excel/Fraud_Risk_Workbook.xlsx`). | Replace blue cell `Assumed_Daily_Tx_Vol` with bank's daily volume. |
| **A2** | Cost per manual analyst review | `5.00` currency units/review | Needed for the Review-Cost vs Fraud-Loss Threshold Calculator. | Replace `Assumed_Review_Cost` with real fully loaded ops cost per alert. |
| **A3** | Post-catch recoverable share vs scenario catch rates | `40%` (`Assumed_Post_Catch_Recovery`) in Threshold Calculator; `20% / 40% / 60%` catch-rate scenarios in R1–R3 | No chargeback or recovery table exists in Kaggle data; keep post-catch recovery separate from scenario catch rates. | Calibrate both inputs from historical alert-disposition data or 50/50 pilot. |
| **A4** | Minimum pilot cycle | `7` days minimum (even if statistical sample finishes earlier) | A 2-day or 3-day test risks weekday/weekend bias. | Enforce >= 1 full calendar week in pilot design. |
| **A5** | Uniform currency | All `Amount` values treated as one currency | Currency symbol/ISO code is omitted in ULB Kaggle dataset. | Confirm single-currency ledger before production thresholds. |
