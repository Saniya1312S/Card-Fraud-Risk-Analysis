# 09. Metrics Dictionary and Weekly Business Review (WBR) View

> Defines every KPI, separates **input metrics** (levers the team controls) from **output metrics** (business results), and sets Red / Amber / Green thresholds grounded in `Data/fraud_cleaned.csv` and `Data/wbr_metrics_baseline.csv`.

---

## 1. Metric Dictionary

| Metric Name | Type | Formula | Source | Owner | Refresh |
|---|---|---|---|---|---|
| **Fraud Rate %** | Output | `COUNT(Class=1) / COUNT(*) * 100` | `fraud_cleaned.csv` / SQL Q1 | Head of Risk | Weekly (WBR) / Daily alert |
| **Fraud Value Rate %** | Output | `SUM(Amount where Class=1) / SUM(Amount) * 100` | `fraud_cleaned.csv` / SQL Q1 | Head of Risk | Weekly (WBR) |
| **500+ Band Fraud Value Share %** | Output | `SUM(Amount where Amount>500 & Class=1) / Total Fraud Value * 100` | SQL Q2 / `fraud_by_amount_band.csv` | Fraud Operations Manager | Weekly (WBR) |
| **500+ Risk-Ranked Queue SLA Compliance %** | Input | `500+ alerts reviewed within SLA / Total 500+ alerts * 100` | Alert case system (To-Be) | Fraud Operations Manager | Daily / Weekly |
| **Reviews per Fraud Found (500+ Queue)** | Input | `Transactions Reviewed (>500) / Fraud Cases Caught (>500)` | SQL Q6 / Case system | Fraud Operations Manager | Weekly (WBR) |
| **Step-Up Challenge Completion Rate (>100)** | Input | `Completed Step-Up Challenges / Triggered Challenges * 100` | Auth gateway logs (To-Be) | Card Product Manager | Weekly (WBR) |
| **Exact-1.00 Velocity Rule Block Coverage %** | Input | `Repeat-velocity bursts blocked / Total repeat micro-bursts * 100` | Rules engine logs (To-Be) | Risk Analytics Team | Weekly (WBR) |
| **Mandatory Metadata Completeness %** | Input | `Transactions with non-null Timestamp, Card ID, Merchant, Channel / Total Transactions * 100` | Warehouse ETL audit (To-Be) | Data / IT Team | Weekly (WBR) |

---

## 2. Weekly Business Review (WBR) Layout

In a Weekly Business Review (WBR), leaders review **input metrics first** (did the team execute the controls?) and **output metrics second** (did fraud rate and fraud value rate improve?).

| Metric Type | Metric Name | Dataset Baseline | WoW Target Direction | Green | Amber | Red |
|---|---|---:|---|---|---|---|
| **Input** | `500+` Queue SLA Compliance % | `0.0%` *(not yet built)* | Up | `>= 95.0%` | `85.0% – 94.9%` | `< 85.0%` |
| **Input** | Reviews per Fraud Found (`500+`) | `267.9` *(blanket review)* | Down | `<= 150` | `151 – 240` | `> 240` |
| **Input** | Step-Up Completion Rate (`> 100`) | `0.0%` *(not yet built)* | Up | `>= 90.0%` | `80.0% – 89.9%` | `< 80.0%` |
| **Input** | Exact-`1.00` Velocity Coverage % | `0.0%` *(not yet built)* | Up | `>= 90.0%` | `75.0% – 89.9%` | `< 75.0%` |
| **Input** | Metadata Completeness % | `0.0%` *(missing fields)* | Up | `>= 99.0%` | `95.0% – 98.9%` | `< 95.0%` |
| **Output** | Fraud Rate % | `0.167%` *(95% CI: `0.152%–0.182%`)* | Down | `<= 0.17%` | `0.18% – 0.25%` | `> 0.25%` |
| **Output** | Fraud Value Rate % | `0.233%` | Down | `<= 0.23%` | `0.24% – 0.35%` | `> 0.35%` |
| **Output** | `500+` Fraud Value Share % | `52.4%` | Down | `<= 45.0%` | `45.1% – 55.0%` | `> 55.0%` |

### How Thresholds Were Derived from the Data
- **Fraud Rate % (`0.167%`):** Upper 95% Wilson CI is `0.182%`, so `<= 0.17%` sits at baseline; `> 0.25%` breaches the `0 to 10` elevated rate (`0.238%`) and triggers a Red dive-deep.
- **Fraud Value Rate % (`0.233%`):** Anchored at baseline (`<= 0.23%`); `> 0.35%` signals a `50%+` spike in financial loss relative to spend.
- **Reviews per Fraud Found (`267.9`):** Blanket review of `500+` requires `268` checks per fraud; risk-ranking aims to cut review workload by at least `40%+` (`<= 150` checks per fraud).
