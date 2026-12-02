# 11. Metric & Dimension Catalogue, Data Roadmap, and 30/60/90-Day Plan

## 1. Metric & Dimension Catalogue

| Item | Kind | Formula / Grain | Source | Owner |
|---|---|---|---|---|
| `Fraud Rate %` | Metric (Output) | `SUM(Class) / COUNT(*)` (per tx grain) | `Data/fraud_cleaned.csv` | Head of Risk |
| `Fraud Value Rate %` | Metric (Output) | `SUM(Amount*Class) / SUM(Amount)` (per tx grain) | `Data/fraud_cleaned.csv` | Head of Risk |
| `Reviews per Fraud Found` | Metric (Input) | `Flagged Tx / Flagged Frauds` (per band) | `SQL Q6` | Fraud Operations Manager |
| `Amount_Band` | Dimension | `0 to 10`, `10 to 50`, `50 to 100`, `100 to 500`, `500+` | `dim_amount_band` | Risk Analytics |
| `Time_Period` | Dimension | Eight 6-hour elapsed blocks (`0 to 6 hrs` .. `42 to 48 hrs`) | `dim_time_period` | Risk Analytics |

---

## 2. Data Roadmap (Now vs Later)

| Now (Supported by Current Data) | Later (Required Engineering Asks — `R7`) |
|---|---|
| Amount-band triage (`0–10` vs `100–500` vs `500+`) | **Real wall-clock timestamps** (unlocks true time-of-day rules `R4`) |
| Elapsed-hour volume vs rate monitoring | **Card / Account ID** (unlocks per-card velocity rules `R3`) |
| Exact-amount monitoring (`1.00`, `0.00`, `99.99`) | **Merchant category, location, channel** (replaces PCA `V1`–`V28` `R5`) |
| What-if Threshold Calculator with editable cost/volume | **Review cost, chargeback fee & recovery outcome** (unlocks true ROI) |

---

## 3. 30 / 60 / 90-Day Rollout Plan

| Phase | Milestones | Owner | Dependencies | Key Risk |
|---|---|---|---|---|
| **Days 1–30** | Deploy `WBR_View` & `Exceptions` weekly cadence; launch `500+` 50/50 holdout pilot (`R1`); ship `0–10` shadow velocity logging (`R3`). | Fraud Ops Mgr + Risk Analytics | Bank daily volume & review cost inputs | Analyst queue backlog > 24h during ramp |
| **Days 31–60** | Confirm `R1` pilot (`10`–`42`d); launch `100–500` step-up pilot (`R2`); deploy gateway schema for real timestamps & card ID (`R7`). | Card Product Mgr + Data/IT | Payment gateway engineering sprint | Customer drop-off > `3%` on step-up |
| **Days 61–90** | Enable live `1.00` velocity blocks (`R3`), validate off-peak rules on real clock timestamps (`R4`), and publish precision-recall baseline (`R5`). | Risk Analytics + Fraud Ops | 30 days of clean `R7` metadata | Rule overfitting on short baseline window |
