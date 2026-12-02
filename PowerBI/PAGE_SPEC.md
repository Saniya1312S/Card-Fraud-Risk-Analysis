# Power BI Page Specification

Documents the **3 existing pages** inside `PowerBI/Credit_Card_Fraud_Risk_Dashboard.pbix` (verified from `Report/Layout`) and **3 new pages** to build in Power BI Desktop.

---

## Existing Pages (in saved `.pbix`)

| Page | Purpose | Visuals | Slicers | Question Answered | Recommendation Supported |
|---|---|---|---|---|---|
| **1. Overview** | Executive fraud exposure at a glance | 5 KPI cards (`Total Transactions`, `Fraud Transactions`, `Fraud Rate %`, `Fraud Transaction`, `Fraud Value Rate %`), Donut (`Fraud vs Legitimate Transactions`), Column chart (`Fraud Rate by Transaction Amount`), Title textbox | `Amount_Band`, `Time_Period` | How often does fraud happen, how much money is lost, and which band has the highest rate? | R1, R6 |
| **2. Fraud Analysis** | Time, concentration, and skew dive-deep | Line chart (`Fraud Rate by Elapsed Time`), Clustered column (`Fraud Frequency vs Financial Impact`, `Transaction Amount Distribution`), Table (`TOP 10 FRAUDULENT TRANSACTIONS`), Note textbox | `Amount_Band`, `Time_Period` | Do fraud cases and fraud money sit in the same bands, and does fraud spike in quiet elapsed periods? | R1, R2, R3, R4 |
| **3. IR (rename to Insights & Risk Recommendations)** | Decision summary for leadership | 3 textboxes summarising key findings and 5 headline recommendations | None | What actions should the fraud team take next? | R1–R7 |

---

## New Pages to Add in Power BI Desktop

### Page 4: Threshold Decision (Cost vs Coverage)
- **Purpose:** Help the Fraud Operations Manager pick the optimal amount cutoff (`>10`, `>50`, `>100`, `>200`, `>500`) using editable volume, review cost, and recovery assumptions.
- **Visuals:**
  - Scatter / Combo chart (`threshold_decision_scenarios[rule_label]` vs `pct_of_fraud_value` and `pct_of_all_tx`)
  - Table showing `rule_label`, `Est Daily Reviews`, `Est Daily Fraud Covered`, `Est Daily Review Cost`, `Est Daily Net Benefit`, `flagged_per_fraud_found` (conditional formatting highlighting highest `Est Daily Net Benefit`)
  - 3 What-If slicer cards (`Param Daily Tx`, `Param Review Cost`, `Param Recovery Share`)
- **Question answered:** Where should the fraud team draw the manual review vs step-up line?
- **Recommendation supported:** R1, R2.

### Page 5: Recommendations and Impact
- **Purpose:** Show estimated Low / Base / High fraud value protected and pilot confirmation timeline for R1–R4.
- **Visuals:**
  - Clustered bar chart of `projected_fraud_value_protected_2day_est` by `rec_id` and `scenario`
  - Matrix table showing `rec_id`, `recommendation`, `baseline_fraud_value_2day`, `projected_fraud_value_protected_2day_est`, `pct_of_total_fraud_value_est`, `days_to_first_signal_est`, `days_to_confirm_est`
  - KPI card: `Selected Scenario Value Protected` (with note: *"Estimates based on stated assumptions; disjoint R1–R3 scope"*)
- **Slicers:** `recommendations_impact_summary[scenario]` (`Low` / `Base` / `High`), `rec_id`.
- **Question answered:** How much fraud value could each control protect, and how long will a pilot take?
- **Recommendation supported:** R1, R2, R3, R4.

### Page 6: Weekly Business Review (WBR View)
- **Purpose:** Give Risk Leadership a weekly operational scorecard separating leading Input controls from lagging Output results.
- **Visuals:**
  - Top table (`Input Metrics`): `500+ Queue SLA %`, `Reviews per Fraud Found`, `Step-Up Completion Rate`, `Exact-1.00 Velocity Coverage %`, `Metadata Completeness %` with Green/Amber/Red thresholds from `Data/wbr_metrics_baseline.csv`
  - Bottom table (`Output Metrics`): `Fraud Rate %` (`0.167%`), `Fraud Value Rate %` (`0.233%`), `500+ Fraud Value Share %` (`52.4%`)
  - Text callout explaining Red/Amber escalation rules
- **Slicers:** `Time_Period`, `Amount_Band` (for Output cross-check).
- **Question answered:** Are operational controls executing on target, and are fraud losses moving in the right direction?
- **Recommendation supported:** R6, R7.
