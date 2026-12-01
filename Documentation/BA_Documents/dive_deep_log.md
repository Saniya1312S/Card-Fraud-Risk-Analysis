# Dive Deep Log — Fraud Radar

Two real analytical traps uncovered and verified during the audit of `Data/fraud_cleaned.csv` (`283,726` rows, `473` frauds).

---

## Issue 1: Why `99.83%` Accuracy Is Meaningless at `0.167%` Fraud

| Stage | Detail |
|---|---|
| **Symptom** | A naive model predicting "every transaction is legitimate" scores `99.83%` accuracy (`283,253 / 283,726`), making risk look negligible. |
| **Check** | Computed `SUM(Class)` and `SUM(Amount where Class=1)` in `SQL/08_dive_deep.sql` and `Python/02_statistical_and_threshold_analysis.py`: recall is `0.0%` and `58,591.39` of fraud value goes undetected. |
| **Root cause** | Extreme class imbalance (`1` fraud in `600` transactions) dominates overall accuracy. |
| **Fix** | Replaced accuracy with four separate KPIs: `Fraud Rate %` (`0.167%`), `Fraud Value Rate %` (`0.233%`), `500+ Value Share %` (`52.4%`), and `Reviews per Fraud Found` (`267.9` at `>500`). |
| **Prevention** | Enforce `Fraud Rate %` and `Fraud Value Rate %` side by side on Page 1 of Power BI, `WBR_View`, and `10_data_health.sql`. |

---

## Issue 2: Elapsed-Seconds `Time` Cannot Be Treated as Clock Time

| Stage | Detail |
|---|---|
| **Symptom** | The 8 lowest-volume hours (`[2, 3, 4, 5, 26, 27, 28, 29]`, exactly 24 hours apart) show a `0.826%` fraud rate (`20.9%` of fraud in `4.2%` of traffic) vs `0.138%` in the other 40 hours. |
| **Check** | Inspected `Time` bounds (`0` to `172,792` seconds = `47.998` hours) and tested Spearman correlation of hourly volume vs fraud count ($\rho = 0.17$, not significant) and vs fraud rate ($\rho = -0.33$). |
| **Root cause** | `Time` is elapsed seconds from the first transaction with no timezone or wall-clock anchor, so calling low-traffic windows "night" would be an unverified guess. |
| **Fix** | Labelled every chart, SQL query (`Q4`, `Q8`), and recommendation (`R4`) as **elapsed hours / low-traffic windows**, treating it as a pattern to confirm once real timestamps are logged. |
| **Prevention** | Gate `R4` production rules behind `R7` (`Mandatory Metadata Completeness >= 99%` including real ISO timestamps). |
