# Fraud Radar: Pilot-Ready Risk Monitoring and Review-Cost Optimisation

**Decision this supports:** Where a fraud team should set its manual review line, and how to prove it works in a pilot.

> Learning project on a public Kaggle dataset, not work done for a bank.

**Start here:** 2-minute read: sections 1 to 3. 10-minute read: add sections 4 to 8. Deep dive: [`Documentation/BA_Documents/`](Documentation/BA_Documents/).

## 1. 60-Second Project Pitch

> In card payments, checking every high-value alert wastes analyst hours because fraud is rare while headline accuracy hides real losses. I analysed 283,726 cleaned public Kaggle transactions spanning about two days using Python, structured queries, Excel, and Power BI. Two findings drive the plan. Half of all fraud cases are tiny payments worth under one percent of total fraud money, often clustering at exact small amounts. Meanwhile, 52.4% of all fraud money sits above 500 in just three percent of traffic. I recommend reviewing payments above five hundred in risk order, adding customer verification for mid-sized payments, and automating rules for tiny repeated charges. Stopping 40% across these separate tiers could protect an estimated 20,874 amount units over two days. We would confirm this in a ten-day split holdout test while monitoring genuine customer drop-off.

## 2. At a Glance

| Item | Summary |
|---|---|
| **Data size** | 283,726 cleaned transactions (473 frauds) across about 48 elapsed hours |
| **Tools** | Python, MySQL 8 syntax (tested locally in SQLite), Excel (`Fraud_Risk_Workbook.xlsx`), Power BI |
| **Key finding** | 500+ holds 52.4% of fraud value (30,682.65) in 3.2% of traffic; 0 to 10 holds 50.3% of cases (238) |
| **Top recommendation** | R1: Review 500+ payments in risk order, paired with R2 step-up (100–500) and R3 rules (0–10) |
| **Estimated result** | 10,437 / 20,874 / 31,311 amount units protected over 2 days at 20% / 40% / 60% stopped (estimate) |
| **Time until we see it** | First sign in 4–5 days; confirmed in 7–10 days at Base (42 days at Low) in a 50/50 pilot |

![Dual-axis bar and line chart of hourly transactions and fraud rate across 48 elapsed hours](Images/10_quiet_hours_fraud_rate.png)

**Figure 1. Hourly Volume vs Fraud Rate Across 48 Elapsed Hours.** Grey bars show total traffic, orange bars mark the 8 quietest hours, and the red line tracks fraud rate % (0.826% vs 0.138%). Supports R4 and R7.

## 3. Business Problem and Stakeholders

Card issuers lose money on approved fraud, yet blocking or reviewing broadly frustrates genuine buyers. Teams must separate how often fraud happens (0.167%) from where money is lost (0.233% fraud value rate).

| Stakeholder | Decision Needed | Primary Deliverable |
|---|---|---|
| Fraud Operations Manager | Where to set manual review cutoffs | [`Excel/Fraud_Risk_Workbook.xlsx`](Excel/Fraud_Risk_Workbook.xlsx) (`Impact_Calculator`) |
| Head of Risk | How to lower fraud value rate without blind blocks | [`00_executive_narrative.md`](Documentation/BA_Documents/00_executive_narrative.md), `WBR_View`, `Exceptions` |
| Card Product Manager | How to verify 100–500 payments with low friction | [`08_recommendation_impact_plan.md`](Documentation/BA_Documents/08_recommendation_impact_plan.md), `pilot_data_plan.md` |
| Data Engineering & Risk Analytics | Which missing fields block velocity & clock rules | [`11_metric_catalogue_and_roadmap.md`](Documentation/BA_Documents/11_metric_catalogue_and_roadmap.md) |

## 4. Problem-to-Result Tree

```mermaid
flowchart LR
    P["Problem: 58,591.39 fraud loss in 283,726 payments (0.167% rate)"] --> C1["Cause 1: High-value tail (>500) holds 52.4% of loss"]
    P --> C2["Cause 2: Micro-fraud (0-10) holds 50.3% of cases"]
    P --> C3["Cause 3: Quiet hours hold 20.9% of fraud in 4.2% of traffic"]
    C1 --> E1["Evidence: 34 frauds in 9,109 payments (30,682.65)"]
    C2 --> E2["Evidence: 238 frauds (449.31); 105 at 1.00"]
    C3 --> E3["Evidence: 99 frauds in 8 quietest elapsed hours (0.826%)"]
    E1 --> A1["Action R1: Risk-ranked 500+ queue"]
    E2 --> A2["Action R3: Automated velocity rules"]
    E3 --> A3["Action R4/R7: Log real timestamps, then off-peak step-up"]
    A1 --> R1["Expected Result (est.): 12,273 protected (20.9%), 4d signal / 10d confirm"]
    A2 --> R2["Expected Result (est.): 180 protected (0.3%, 95 cases), 4d / 7d"]
    A3 --> R3["Expected Result (est.): 2,897 protected after real timestamps (7d / 13d)"]
```

*How to read this diagram: Follow left-to-right from the overall fraud problem through its causes, dataset evidence, actions, and estimated 2-day Base results. Estimates are projections from this dataset and stated assumptions, not real results.*

## 5. Why These Tools

| Tool | What I Used It For | Why This Tool (with Data Size) | What It Cannot Do Here |
|---|---|---|---|
| **Python** | Cleaning, deduplication, threshold & Wilson checks | Repeatable audit on 283,726 rows in seconds | Interactive manager filtering |
| **SQL** | Star-mart joins, Weekly Business Review (`LAG`), Q6 thresholds | Mirrors warehouse extract-transform-load (MySQL 8 syntax tested in SQLite) | Not run on a live MySQL 8 server |
| **Excel** | `Fraud_Risk_Workbook.xlsx` Threshold Calculator & Weekly Business Review | Excel can hold at most 1,048,576 rows per sheet. 283,726 rows fit, but formulas and PivotTables on that many rows are slow, so Excel holds summary tables (amount bands, thresholds) and runs the what-if calculator. | Live drill-down on raw rows |
| **Power BI** | 3-page `.pbix` dashboard on `Data/fraud_cleaned.csv` | Interactive slicers for managers who do not open notebooks | Pages 4–6 (`PAGE_SPEC.md`) not built yet |

*Why no machine-learning model:* The business question was where to draw the manual review line and how to pilot it; anonymised `V1`–`V28` features without card ID or merchant limit business explainability (noted as a next step).

## 6. Key Findings

**Finding 1: High-value payments hold half of all fraud money.**
- What we found: The 500+ band holds **52.4%** of fraud value (30,682.65 across 34 frauds) in 3.2% of traffic (9,109 payments, 0.373% rate).
- Why it matters: Blanket reviewing every 500+ payment takes 268 checks per fraud found.
- What to do: R1: Review 500+ payments in risk order.
- How sure: High, 34 cases and a 2.3x rate gap over all other payments.

**Finding 2: Half of fraud cases are tiny payments worth under 1% of fraud money.**
- What we found: The 0 to 10 band holds **50.3%** of fraud cases (238) for 0.8% of value (449.31), with 105 cases (22.2%) at exact 1.00 and 27 at 99.99 (8.18% rate).
- Why it matters: Manual review costs more than the loss prevented here.
- What to do: R3: Automated velocity rules for 0 to 10 and 99.99.
- How sure: High on counts (238 cases); Medium on card-testing cause because card ID is absent.

**Finding 3: Blocking everything above 100 disturbs 1 in 5 genuine payments.**
- What we found: Payments above 100 hold **88.3%** of fraud value (51,734.93) in 19.9% of traffic (56,399 payments), with 21,052.28 in 100 to 500.
- Why it matters: Hard blocks above 100 hurt too many genuine shoppers.
- What to do: R2: One-time passcode (OTP) step-up verification for 100 to 500.
- How sure: High (125 of 473 frauds).

**Finding 4: Fraud stays steady when genuine traffic drops.**
- What we found: The 8 quietest elapsed hours hold **20.9%** of fraud (99 cases) in 4.2% of traffic (0.826% vs 0.138%).
- Why it matters: Off-peak windows offer focused verification once real timestamps exist.
- What to do: R4 & R7: Capture real clock timestamps, then tighten off-peak step-up.
- How sure: Medium, because `Time` is elapsed seconds, not clock time.

**Finding 5: Overall accuracy (99.83%) hides losses.**
- What we found: Saying every payment is legitimate scores **99.83%** accuracy while missing 58,591.39 in losses, and mean fraud (123.87) hides the typical fraud (median 9.82 vs 22.00 legitimate).
- Why it matters: Teams cannot manage risk using accuracy or mean alone.
- What to do: Track fraud rate, fraud value rate, and 500+ share weekly (`WBR_View`).
- How sure: High (reconciled across Python, SQL, and Excel).

## 7. Recommendations and What Happens If We Follow Them

*First sign* means early directional difference in pilot data; *confirmed* means enough traffic to judge the rule over a full 7-day+ weekly cycle. Because R1 (>500), R2 (100–500), and R3 (0–10) use separate amount bands (50–100 and 10–50 excluded), their estimates may be added (10,436.85 / 20,873.69 / 31,310.55 combined, estimate). Day counts are planning estimates based on an assumed 141,863 transactions per day (dataset volume divided by its 2-day span); replace with the real daily volume. Full cards live in [`Documentation/BA_Documents/08_recommendation_impact_plan.md`](Documentation/BA_Documents/08_recommendation_impact_plan.md).

**R1: Review 500+ payments in risk order.**
- What to do: Fraud Operations Manager prioritises 500+ alerts by risk score instead of blanket review.
- Why: 30,682.65 fraud value across 34 frauds (268 checks per fraud).
- If we follow it, we expect (estimate): 6,136.53 (10.5%) / 12,273.06 (20.9%) / 18,409.59 (31.4%) protected over 2 days (30,682.65 x 20/40/60% stopped).
- First sign after: 4–21 days (5d Base) from pilot volume. We can be sure after: 7–42 days (10d Base).
- How we will check: 50/50 holdout watching reviews per fraud (<=150 target).

**R2: Add step-up verification for 100 to 500.**
- What to do: Card Product & Risk add one-time passcode step-up for risk-flagged 100–500 traffic.
- Why: 21,052.28 fraud value across 91 frauds.
- If we follow it, we expect (estimate): 4,210.46 (7.2%) / 8,420.91 (14.4%) / 12,631.37 (21.6%) protected (21,052.28 x 20/40/60% stopped).
- First sign after: 4–8 days (4d Base). We can be sure after: 7–16 days (7d Base).
- How we will check: 50/50 holdout watching step-up pass rate (>=90%) and genuine drop-off (<3% stop rule).

**R3: Automate velocity rules for 0 to 10 and 99.99.**
- What to do: Fraud Operations Manager deploys repeat-burst velocity rules.
- Why: 238 frauds in 0–10 (449.31) plus 27 at 99.99.
- If we follow it, we expect (estimate): 89.86 / 179.72 / 269.59 protected (47.6 / 95.2 / 142.8 cases stopped at 20/40/60% of 449.31).
- First sign after: 4 days. We can be sure after: 7 days (minimum 1-week cycle).
- How we will check: Repeat-burst block rate vs 0–10 fraud count.

*Enablers and later steps:* R4 off-peak step-up after logging real timestamps (1,448 / 2,897 / 4,345 est.); R5 model rules on raw attributes; R6 Weekly Business Review (`WBR_View`); R7 capture clock time, card ID, merchant, and review cost.

```mermaid
timeline
    title Fraud Pilot Validation Timeline (Base 40% Scenario, 141,863 transactions per day assumption)
    Day 0 : Launch 50/50 holdout pilot
    Day 4-5 : First sign on R1, R2, R3
    Day 7-10 : Confirmed for R1, R2, R3 (1+ full week)
    Day 42 : Worst-case confirmation (R1 Low 20% scenario)
```

## 8. Statistics, Dashboards, and Next Steps

- **Statistics used:** This repo keeps one statistical method: **a likely range (the 95% Wilson range)** for small groups (Findings 1 and 4; full worked example in [`Documentation/statistical_appendix.md`](Documentation/statistical_appendix.md)).
- **Built dashboards:** Power BI (`PowerBI/Credit_Card_Fraud_Risk_Dashboard.pbix`: 3 built pages — Overview, Fraud Analysis, IR; Pages 4–6 planned in `PowerBI/PAGE_SPEC.md`); Excel (`Excel/Fraud_Risk_Workbook.xlsx`: 18 sheets including `Start_Here`, 4 charts, 14/14 Checks PASS, no PivotTables). Open `Start_Here` first, then adjust blue inputs on `Impact_Calculator`.
- **Limitations & next steps:** 2-day span only (141,863 transactions per day assumption = 283,726 / 2); no clock timestamps, card ID, merchant, or review cost (5.00 per review and 40% post-catch recovery are editable assumptions). Next: (1) re-export Power BI screenshots with both slicers cleared; (2) ingest real timestamps, card IDs, and review costs (R7); (3) run the 10-day 50/50 holdout pilot.

![Grouped bar chart comparing exact amounts 1.00, 0.00, and 99.99 between fraud and genuine transactions](Images/11_card_testing_amounts.png)

**Figure 2. Exact-Amount Clustering in Fraud vs Genuine Transactions.** Red bars show % of fraud cases and blue bars show % of genuine payments at 1.00 (22.2% vs 4.8%), 0.00 (5.3% vs 0.6%), and 99.99 (5.7% vs 0.1%). Supports R3.

![Power BI Fraud Analysis page showing elapsed-time spikes, frequency vs financial impact, amount distribution, and top 10 frauds](Images/dashboard_page2.png)

**Figure 3. Power BI Fraud Analysis Page (Page 2).** Shows elapsed-hour peaks (1.335%–1.556%), frequency vs value (0–10: 50% cases / 1% value; 500+: 7% cases / 52% value), and top 10 frauds (2,125.87 max). Supports R1, R3, R4.

<details>
<summary>More details: Data and cleaning, more findings, Excel workbook guide, repo map, how to reproduce, and glossary</summary>

### Data and Cleaning
- **Source & size:** ULB Credit Card Fraud dataset (Kaggle, Sept 2013): 284,807 raw rows -> 283,726 cleaned rows after removing 1,081 exact 31-column duplicates (19 frauds) with zero nulls and zero negative amounts.
- **Key fields:** `Time` (elapsed seconds from first transaction, 0 to 172,792, NOT clock time), `Amount` (transaction amount, no currency unit stated), `Class` (1 = fraud, 0 = genuine), `V1`–`V28` (anonymised Principal Component Analysis features), `Amount_Band` (right-closed tiers: 0–10, 10–50, 50–100, 100–500, 500+), `Time_Period` (6-hour elapsed blocks), `Elapsed_Hour` (0–47), `Transaction_Type` (Fraud vs Legitimate).

### More Findings & Power BI Page 1 Note
- Top 5 individual frauds total 8,232.20 (14.1% of value; max 2,125.87); 6-hour elapsed rates range from 0.076% (27 cases) to 0.520% (60 cases).
- [`Images/dashboard_page1.png`](Images/dashboard_page1.png) shows 284K transactions, 473 frauds (0.167%), 58.59K fraud value (0.233%), amount charts, and `0 to 10` / `0 to 6 hrs` slicers highlighted *(out of date and queued for re-export with slicers cleared)*.

### Excel Workbook Guide (`Excel/Fraud_Risk_Workbook.xlsx`)
| Group | Sheets |
|---|---|
| **Read first** | `Start_Here`, `README_Guide`, `Executive_Dashboard`, `Insights` |
| **Analysis** | `Analysis` |
| **Decision tools** | `Impact_Calculator` (blue assumptions + Low/Base/High dropdown), `WBR_View`, `Exceptions`, `Pilot_Scorecard` |
| **Data and checks** | `Checks` (14/14 PASS), `Data_Notes`, `Data_KPIs`, `Data_Amount_Band`, `Data_Time_Period`, `Data_Thresholds`, `Data_Exact_Amounts`, `Data_Quiet_Hours`, `Data_Tx_Type` |

### Repo Map and How to Reproduce
- **Structure:** `Data/` (`fraud_cleaned.csv`, `sql_results/`, `stat_results/`) | `SQL/` (`00`–`10`, `99_run_all.sql`, `fraud_risk_analysis.sql`, `README.md`) | `Python/` (`02`–`05`, `verify_numbers.py`, `.ipynb`) | `Excel/` (`Fraud_Risk_Workbook.xlsx`) | `PowerBI/` (`.pbix`, specs) | `Documentation/` (`00`–`11`, `dive_deep_log.md`, `pilot_data_plan.md`, `statistical_appendix.md`, `interview_kit.md`).
- **Reproduce:** `pip install -r requirements.txt` -> `python Python/05_run_sql_pipeline_sqlite.py` -> `python Python/verify_numbers.py` (44/44 PASS).

### Glossary
- **PCA:** Principal Component Analysis (anonymised numeric features `V1`–`V28`).
- **OTP:** One-time passcode customer check.
- **WBR:** Weekly Business Review.
- **Wilson range:** Likely range safe for small fraud counts.
- **Holdout pilot:** 50/50 test vs control split.
- **Amount units:** Transaction value without currency symbol.
- **SQL:** Structured Query Language.

</details>
