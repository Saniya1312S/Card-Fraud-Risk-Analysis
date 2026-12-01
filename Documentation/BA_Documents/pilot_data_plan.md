# Pilot Data Plan & Readiness Table — Fraud Radar

## 1. Pre-Pilot Data Plan (`R1`: `500+` Risk-Ranked Queue)

| Item | Specification |
|---|---|
| **Pilot objective** | Validate whether risk-ranking `500+` alerts reduces fraud value loss and analyst checks per fraud without harming genuine cardholders. |
| **Control vs Treatment** | 50/50 randomized holdout on incoming `Amount > 500` transactions (`50%` baseline blanket/existing flow vs `50%` risk-ranked queue + step-up). |
| **Primary metrics** | **Output:** `500+` Fraud Value Rate % (baseline `0.320%`) and `500+` Fraud Rate % (baseline `0.373%`). **Input:** Reviews per Fraud Found (baseline `267.9`, target `<= 150`) and Queue SLA % (`>= 95%`). |
| **Collection method** | Log transaction ID, `Amount`, risk-score tier, step-up challenge outcome, analyst disposition, and 30-day chargeback flag into `fraud_mart.pilot_scorecard_view` (`SQL/09_pilot_scorecard.sql`). |
| **Duration** | `10` days at dataset's 2-day span daily volume (`141,863` tx/day; `4,554.5` tx/day in `500+`), floored at `7` days minimum to cover a full weekday/weekend cycle (editable in `Excel/Fraud_Risk_Workbook.xlsx` -> `Impact_Calculator`). |
| **Success criteria** | `>= 25%` lower fraud value rate in Treatment vs Control AND reviews per fraud found `<= 150`. |
| **Stop rule** | Abort or roll back immediately if false-decline customer complaints exceed `0.5%` of `500+` volume or analyst queue backlog exceeds `24` hours. |
| **Owner** | Fraud Operations Manager (execution) + Risk Analytics Team (daily readout). |

---

## 2. Control Readiness Table by Amount Band

| Amount Band | Share of Tx | Share of Fraud Cases | Share of Fraud Value | Control Readiness | Rationale |
|---|---:|---:|---:|---|---|
| **`0 to 10`** | `35.2%` | `50.3%` | `0.8%` | **Ready for Automation (`R3`)** | High volume (`99,821` tx), tiny loss per case (`1.89` avg); manual review (`783` checks/fraud) destroys ROI. |
| **`10 to 50`** | `31.8%` | `11.6%` | `2.6%` | **Standard Monitoring (Excluded from R1–R3)** | Lowest fraud rate (`0.061%`); no extra friction justified. |
| **`50 to 100`** | `13.1%` | `11.6%` | `8.3%` | **Standard Monitoring (Excluded from R1–R3)** | Moderate rate (`0.148%`); watch for `99.99` exact-amount rule (`8.18%` fraud rate). |
| **`100 to 500`** | `16.7%` | `19.2%` | `35.9%` | **Ready for Step-Up Auth (`R2`)** | High value (`21,052.28`), `99.8%` genuine; OTP/app-push protects spend with low friction. |
| **`500+`** | `3.2%` | `7.2%` | `52.4%` | **Ready for Risk-Ranked Queue (`R1`)** | Highest rate (`0.373%`) and majority of money (`30,682.65`); small enough (`9,109` tx) for ranked analyst review. |
