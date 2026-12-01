# Power BI Data Model and DAX Reference

## 1. Tables and Relationships

| Table | Source CSV | Grain | Relationship |
|---|---|---|---|
| `fraud_cleaned` | `Data/fraud_cleaned.csv` | 1 row per transaction (`283,726` rows) | Fact table (main model) |
| `fraud_feature_summary` | `Data/fraud_feature_summary.csv` | 1 row per V-feature (`28` rows) | Disconnected summary table |
| `threshold_decision_scenarios` | `Data/threshold_decision_scenarios.csv` | 1 row per threshold (`10, 50, 100, 200, 500`) | Disconnected decision table + What-If parameters |
| `recommendations_impact_summary` | `Data/recommendations_impact_summary.csv` | 1 row per Rec ID × Scenario (`12` rows) | Disconnected scenario table |
| `wbr_metrics_baseline` | `Data/wbr_metrics_baseline.csv` | 1 row per WBR KPI (`8` rows) | Disconnected scorecard table |

### Model Settings on `fraud_cleaned`
- `Amount_Band` -> Sort by column -> `Amount_Band_Order`
- `Time_Period` -> Sort by column -> `Time_Period_Order`
- `Time`, `Time_Hours`, `Elapsed_Hour`, `Class` -> Summarization: `Don't summarize`

---

## 2. Core Measures (Pages 1–3)

```DAX
Total Transactions = COUNTROWS(fraud_cleaned)
-- Plain English: Count of cleaned transactions (283,726 baseline).

Fraud Transactions = CALCULATE(COUNTROWS(fraud_cleaned), fraud_cleaned[Class] = 1)
-- Plain English: Count of confirmed fraud transactions (473 baseline).

Legitimate Transactions = CALCULATE(COUNTROWS(fraud_cleaned), fraud_cleaned[Class] = 0)
-- Plain English: Count of non-fraud transactions (283,253 baseline).

Fraud Rate % = DIVIDE([Fraud Transactions], [Total Transactions])
-- Plain English: Share of transactions that are fraud (0.167% baseline).

Total Transaction Value = SUM(fraud_cleaned[Amount])
-- Plain English: Total spend across all transactions (25,102,001.68 baseline).

Fraud Transaction Value = CALCULATE(SUM(fraud_cleaned[Amount]), fraud_cleaned[Class] = 1)
-- Plain English: Total currency lost to fraud (58,591.39 baseline).

Fraud Value Rate % = DIVIDE([Fraud Transaction Value], [Total Transaction Value])
-- Plain English: Share of total transaction value that is fraud (0.233% baseline).

Avg Transaction Amount = AVERAGE(fraud_cleaned[Amount])
-- Plain English: Mean amount across all transactions (88.47 baseline).

Avg Fraud Amount = CALCULATE(AVERAGE(fraud_cleaned[Amount]), fraud_cleaned[Class] = 1)
-- Plain English: Mean fraud transaction size (123.87 baseline).

Median Amount = MEDIAN(fraud_cleaned[Amount])
-- Plain English: Middle transaction amount (9.82 for fraud vs 22.00 for legitimate).

P90 Amount = PERCENTILE.INC(fraud_cleaned[Amount], 0.9)
-- Plain English: 90th percentile transaction amount.

% of Fraud Transactions =
DIVIDE([Fraud Transactions], CALCULATE([Fraud Transactions], ALL(fraud_cleaned[Amount_Band])))
-- Plain English: Each amount band's share of total fraud cases.

% of Fraud Value =
DIVIDE([Fraud Transaction Value], CALCULATE([Fraud Transaction Value], ALL(fraud_cleaned[Amount_Band])))
-- Plain English: Each amount band's share of total fraud money.
```

---

## 3. Threshold Decision & Impact Measures (Pages 4–6)

Create three Numeric Range What-If Parameters in Power BI Desktop (`Modeling > New parameter > Numeric range`):
- `Param Daily Tx` (`10,000` to `500,000`, default `141,863`)
- `Param Review Cost` (`1` to `50`, default `5`)
- `Param Recovery Share` (`0.10` to `0.90`, default `0.40`)

```DAX
Est Daily Reviews =
SUMX(
    threshold_decision_scenarios,
    DIVIDE(threshold_decision_scenarios[pct_of_all_tx], 100) * 'Param Daily Tx'[Param Daily Tx Value]
)
-- Plain English: Estimated manual alerts per day at the selected daily volume assumption.

Est Daily Review Cost = [Est Daily Reviews] * 'Param Review Cost'[Param Review Cost Value]
-- Plain English: Daily analyst review cost for the selected threshold.

Est Daily Fraud Covered =
SUMX(
    threshold_decision_scenarios,
    DIVIDE(threshold_decision_scenarios[pct_of_fraud_value], 100)
        * DIVIDE([Fraud Transaction Value], [Total Transactions])
        * 'Param Daily Tx'[Param Daily Tx Value]
)
-- Plain English: Gross fraud exposure covered per day at the chosen threshold.

Est Daily Net Benefit =
([Est Daily Fraud Covered] * 'Param Recovery Share'[Param Recovery Share Value]) - [Est Daily Review Cost]
-- Plain English: Estimated fraud recovered per day minus manual review cost.

Selected Scenario Value Protected =
SUM(recommendations_impact_summary[projected_fraud_value_protected_2day_est])
-- Plain English: Estimated 2-day fraud value protected under the selected Low/Base/High slicer.
```
