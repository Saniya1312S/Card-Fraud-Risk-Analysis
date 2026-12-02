# Fraud Radar: Pilot-Ready Risk Monitoring and Review-Cost Optimisation

**Decision this supports:** Where a fraud team should set its review line, and how to prove it works in a pilot.

> Learning project on a public Kaggle dataset, not work done for a bank.

![Python](https://img.shields.io/badge/Python-Pandas%20%7C%20SciPy-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-MySQL%208-4479A1?logo=mysql&logoColor=white)
![Excel](https://img.shields.io/badge/Excel-Threshold%20Calculator-217346?logo=microsoftexcel&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-DAX%20Dashboard-F2C811?logo=powerbi&logoColor=black)

![Power BI fraud risk dashboard showing five headline KPIs, amount-band fraud rates, elapsed-time spikes, and active slicers](Images/dashboard_page1.png)

**Figure 1. Power BI Overview and Fraud Analysis Snapshot.** Shows `284K` transactions, `473` frauds (`0.167%`), `58.59K` fraud value (`0.233%`), amount-band charts, elapsed-time line, and `Amount_Band` (`0 to 10`) / `Time_Period` (`0 to 6 hrs`) slicers highlighted. Supports `R1` (`500+` = `52.4%` value) and `R3` (`0–10` = `50.3%` cases). *Note: this screenshot is out of date and will be re-exported (it still includes three charts that now sit on Page 2, with slicers active).*

| 283,726 | 473 | 0.167% | 0.233% | 52.4% |
|:---:|:---:|:---:|:---:|:---:|
| **transactions analysed** | **fraud cases** | **fraud rate** | **fraud value rate** | **of fraud value sits in "500+"** |

## Table of Contents
1. [Executive Summary](#1-executive-summary)
2. [How This Works in the Real World](#2-how-this-works-in-the-real-world)
3. [Business Problem, Stakeholders & Problem Tree](#3-business-problem-stakeholders--problem-tree)
4. [Dataset & Data Quality Scorecard](#4-dataset--data-quality-scorecard)
5. [Approach in 5 Steps & SQL Pipeline](#5-approach-in-5-steps--sql-pipeline)
6. [Key Findings (Insight, So What, Action)](#6-key-findings-insight-so-what-action)
7. [Recommendations, Estimated Impact & Timeline](#7-recommendations-estimated-impact--timeline)
8. [Dashboards (Excel & Power BI)](#8-dashboards-excel--power-bi)
9. [How to Read the Repo & Project Structure](#9-how-to-read-the-repo--project-structure)
10. [Limitations](#10-limitations)
11. [How to Reproduce](#11-how-to-reproduce)
12. [Documentation Links](#12-documentation-links)

---

## 1. Executive Summary

- **Problem:** Fraud occurs in only `0.167%` of card transactions (`473` of `283,726`), so overall volume and `99.83%` accuracy hide losses while blanket manual review overwhelms analysts (`268` checks per fraud even above `500`).
- **Biggest finding:** Fraud count and fraud money sit in opposite places—`0 to 10` holds `50.3%` of fraud cases (`238`) for `0.8%` of value, whereas `500+` holds `52.4%` of fraud value (`30,682.65`) in `3.2%` of traffic (`9,109` transactions).
- **Top recommendation:** Deploy a three-tier policy—a risk-ranked queue for `500+` (`R1`), step-up authentication for `100 to 500` (`R2`), and automated velocity rules for `0 to 10` (`R3`).
- **Estimated impact:** I estimated that stopping `20% / 40% / 60%` of fraud value across those three non-overlapping bands (`50 to 100` and `10 to 50` excluded) would protect `10,437 / 20,874 / 31,311` (`17.8% / 35.6% / 53.4%` of baseline fraud value) over a two-day window (**projected, estimate based on stated assumptions**).
- **How long until we know:** A 50/50 holdout pilot using `141,863` tx/day (*assumption: dataset volume divided by its 2-day span; replace with the real daily volume*) is estimated to give a first directional signal in `4–5` days and confirm at `80%` power in `7–10` days (`42` days under the conservative `20%` Low scenario for `500+`).

---

## 2. How This Works in the Real World

In card issuing, every payment follows a five-step loop: **transaction -> rule check -> review queue -> decision -> feedback**. Automated rules score each swipe in milliseconds: low-risk payments pass silently, mid-risk payments trigger customer step-up (such as an OTP), and high-value/high-risk alerts land in a fraud analyst queue. Each manual alert costs real analyst minutes and risks annoying genuine customers, so blanket reviewing `268` alerts per fraud loses money. On Monday WBRs, Fraud Operations reviews alert-queue SLA and reviews-per-fraud before validating a 50/50 holdout pilot (`Pilot_Scorecard`) against chargeback feedback.

---

## 3. Business Problem, Stakeholders & Problem Tree

A card issuer carries direct losses when fraudulent transactions are approved, yet checking or blocking too broadly drives away genuine customers. Risk teams need to separate **how often** fraud occurs (`0.167%`) from **where money is lost** (`0.233%` fraud value rate) so review effort matches exposure.

```mermaid
flowchart TD
    P["Problem: 58,591.39 fraud loss hidden inside 283,726 transactions (0.167% rate)"] --> C1["Cause 1: High-value tail (>500) drives 52.4% of fraud money"]
    P --> C2["Cause 2: Micro-fraud (<=10) drives 50.3% of cases via card-testing amounts"]
    P --> C3["Cause 3: Fraud arrival stays steady during low-traffic windows"]
    C1 --> E1["Evidence: 34 frauds in 9,109 tx (0.373% rate; 268 reviews/fraud)"]
    C2 --> E2["Evidence: 105 frauds at 1.00 (22.2%), 25 at 0.00, 27 at 99.99 (8.18% rate)"]
    C3 --> E3["Evidence: 8 quietest elapsed hours hold 20.9% of fraud in 4.2% of tx (0.826%)"]
    E1 --> A1["Action R1/R2: Risk-ranked 500+ queue + step-up auth for 100-500"]
    E2 --> A2["Action R3: Automated velocity rules for small repeated charges"]
    E3 --> A3["Action R4/R7: Capture real clock timestamps, then tighten off-peak step-up"]
```

*How to read this diagram: Follow top-to-bottom from the main problem box to its three root causes, the verified dataset evidence beneath each cause, and the mapped actions (`R1`–`R7`).*

| Stakeholder | Decision Needed | Primary Artifact |
|---|---|---|
| **Fraud Operations Manager** | Where to draw manual review thresholds and size analyst queues | Excel Threshold Calculator (`Excel/Fraud_Risk_Workbook.xlsx`), SQL Q6 |
| **Head of Risk** | How to reduce fraud value rate (`0.233%`) without blind controls | `00_executive_narrative.md`, `WBR_View`, `Exceptions` |
| **Card Product Manager** | How to add verification in `100 to 500` without hurting genuine spend | Step-up recommendation (`R2`), `pilot_data_plan.md` |
| **Risk Analytics & Data/IT** | Which missing fields block velocity and time-of-day rules | `11_metric_catalogue_and_roadmap.md`, `R5`–`R7` |

---

## 4. Dataset & Data Quality Scorecard

- **Source:** ULB Machine Learning Group Credit Card Fraud Detection (Kaggle), European cardholders, September 2013 (~48 elapsed hours). Raw `creditcard.csv` (~144 MB) is excluded from git; download instructions live in [`Data/README.md`](Data/README.md).
- **Cleaned base:** `283,726` rows × `31` raw columns (`473` fraud, `283,253` legitimate; `25,102,001.68` total value, `58,591.39` fraud value).

| Quality Check | Result | Action Taken |
|---|---|---|
| Missing values | `0` across all 31 columns | None needed (`SQL/03_validate_load.sql`) |
| Exact 31-column duplicates | `1,081` rows (`19` were fraud) | Removed to prevent double-counting identical transactions (`SQL/04_clean_staging.sql`) |
| Invalid / negative amounts | `0` | Verified range `0.00` to `25,691.16` |
| Zero-amount authorizations | `1,808` rows (`25` frauds, `1.38%` rate) | Kept (`0.00` behaves like card-testing probes) |
| Missing operational fields | No real clock time, card ID, merchant, channel, or review cost | Reported `Time` strictly as elapsed seconds; cost/volume inputs isolated as assumptions |

---

## 5. Approach in 5 Steps & SQL Pipeline

1. **Audit & clean in Python:** Removed `1,081` exact duplicates and engineered `Transaction_Type`, `Time_Hours`, `Time_Period`, `Elapsed_Hour`, and `Amount_Band`.
2. **Calculate 10 headline KPIs:** Separated count metrics (`0.167%` fraud rate) from money metrics (`0.233%` fraud value rate) and medians (`9.82` fraud vs `22.00` legitimate).
3. **Structured SQL pipeline (MySQL 8 syntax; logic tested locally in SQLite; not executed on a MySQL 8 server):** [`SQL/README.md`](SQL/README.md) documents `01_setup.sql` through `99_run_all.sql` (`raw -> staging -> mart -> WBR/exceptions/pilot/data_health`) alongside the 9 core queries (`SQL/fraud_risk_analysis.sql`). `Python/05_run_sql_pipeline_sqlite.py` runs equivalent checks locally in SQLite and writes `Data/load_reconciliation.csv`.
4. **Validate statistical confidence & threshold trade-offs:** Ran `Python/02_statistical_and_threshold_analysis.py` (full test tables moved to [`Documentation/statistical_appendix.md`](Documentation/statistical_appendix.md)).
5. **Translate into decisions & tools:** Built the 3-page Power BI `.pbix`, the formula-driven Excel workbook (`Excel/Fraud_Risk_Workbook.xlsx`), and stakeholder BA documents (`00`–`11`).

| Area | Tools | Used For |
|---|---|---|
| **Python** | Pandas, NumPy, Matplotlib, Seaborn (`Credit_Card_Fraud_Risk_Analytics.ipynb`); **SciPy only in** `Python/02_statistical_and_threshold_analysis.py` | Cleaning, EDA, KPIs, impact sizing, statistical checks, `verify_numbers.py` |
| **SQL** | MySQL 8 syntax (`SQL/00`–`10`, `99_run_all.sql`, `fraud_risk_analysis.sql`); logic tested locally in SQLite (`05_run_sql_pipeline_sqlite.py`); not executed on a MySQL 8 server | ETL reconciliation, mart joins, WBR, exceptions, pilot scorecard, 9 analytical queries (`Q8` uses `FLOOR`) |
| **Excel** | `openpyxl` (`Excel/Fraud_Risk_Workbook.xlsx`) | Formula summaries, Review-Cost vs Fraud-Loss Calculator, `WBR_View`, `Exceptions`, `Pilot_Scorecard`, 14 `PASS` checks |
| **Power BI** | DAX measures (`PowerBI/Credit_Card_Fraud_Risk_Dashboard.pbix`) | 3 existing interactive pages + 3 planned specs (`PAGE_SPEC.md`) |

---

## 6. Key Findings (Insight, So What, Action)

1. **High-value exposure (`500+`):** `500+` holds `52.4%` of fraud value (`30,682.65` across `34` frauds) in just `3.2%` of traffic (`9,109` transactions, `0.373%` fraud rate). **So what:** Blanket reviewing every `500+` payment requires `268` checks per fraud found and touches `99.6%` genuine customers. **Action:** `R1` (risk-ranked queue). **Confidence:** High (`500+` vs rest confidence ranges do not overlap; `2.3x` rate).
2. **Mid-to-high coverage (`> 100`):** Transactions above `100` carry `88.3%` of all fraud value (`51,734.93` across `125` cases) in `19.9%` of traffic (`56,399` transactions), with `21,052.28` sitting in `100 to 500`. **So what:** Hard-blocking above `100` would disrupt nearly 1 in 5 genuine transactions (`451` checks per fraud). **Action:** `R2` (step-up authentication for `100 to 500`). **Confidence:** High (`125` of `473` frauds; `88.3%` cumulative value).
3. **Frequency vs value split (`0 to 10`):** Half of all fraud cases (`50.3%`, `238` of `473`) occur at `10` or below, yet they account for only `0.8%` of fraud value (`449.31`). **So what:** Manual analyst review costs more than the loss prevented in this band, so alerts here must be automated. **Action:** `R3` (automated velocity rules). **Confidence:** High (`238` frauds across `99,821` transactions).
4. **Card-testing exact-amount cluster:** `22.2%` of all frauds (`105` cases) are exactly `1.00`, `5.3%` (`25`) are `0.00`, `36.2%` (`171`) are `<= 1.00`, and `5.7%` (`27`) are `99.99` (`8.18%` fraud rate at `99.99`). **So what:** Criminals appear to validate stolen cards with micro-charges before high-value purchases; stopping them early protects downstream spend. **Action:** `R3` + `R7` (capture card ID to enforce velocity caps). **Confidence:** Medium-High (`105` cases at `1.00`; card ID is absent so repeat attempts per card cannot be confirmed directly).
5. **Low-traffic elapsed windows:** The 8 quietest elapsed hours (`[2–5, 26–29]`, picked solely by lowest volume, 24 hours apart) hold `20.9%` of all fraud (`99` cases) in `4.2%` of traffic (`11,987` transactions)—a `0.826%` fraud rate vs `0.138%` in the other 40 hours (`6.0x`). **So what:** Fraud stays relatively steady when legitimate traffic drops, pointing to an off-peak control opportunity once clock time is logged. **Action:** `R4` + `R7`. **Confidence:** High on volume separation (`99` vs `374` cases); Medium on operational timing until real timestamps replace elapsed seconds.
6. **Headline KPI trap:** Saying "all transactions are legitimate" gives `99.83%` accuracy while catching zero fraud, and average fraud (`123.87`) hides that typical fraud is smaller than typical genuine spend (median `9.82` vs `22.00`). **So what:** Monitoring teams must track fraud rate (`0.167%`), fraud value rate (`0.233%`), and `500+` share (`52.4%`) weekly. **Action:** `R6` (`WBR_View`). **Confidence:** High (`283,726` transactions reconciled across Python, SQL, and Power BI).

![Dual-axis bar and line chart of hourly transactions and fraud rate across 48 elapsed hours](Images/10_quiet_hours_fraud_rate.png)

**Figure 2. Hourly Traffic Volume vs Fraud Rate Across 48 Elapsed Hours.** Grey bars show total transactions per hour (left axis), orange bars mark the 8 quietest hours, and the red line tracks fraud rate % (right axis). Quiet hours hold `20.9%` of fraud in `4.2%` of traffic (`0.826%` vs `0.138%`). Supports `R4` and `R7`.

![Grouped bar chart comparing exact amounts 1.00, 0.00, and 99.99 between fraud and genuine transactions](Images/11_card_testing_amounts.png)

**Figure 3. Exact-Amount Clustering in Fraud vs Genuine Transactions.** Red bars show `% of fraud cases` and blue bars show `% of genuine transactions` at `1.00`, `0.00`, and `99.99`. Fraud spikes at `1.00` (`22.2%` vs `4.8%`), `0.00` (`5.3%` vs `0.6%`), and `99.99` (`5.7%` vs `0.1%`). Supports `R3` automated velocity rules.

**More findings (detail):**

| Topic | Evidence |
|---|---|
| **Top 5 concentration** | Top 5 individual frauds total `8,232.20` (`14.1%` of fraud value); max single fraud is `2,125.87`. |
| **Elapsed 6-hour periods** | Rates span `0.076%` (`30–36 hrs`, `27` frauds) to `0.520%` (`24–30 hrs`, `60` frauds) — treat individual blocks carefully (`27–91` cases each). |
| **Anonymised PCA features** | `V17` (`-0.313`), `V14` (`-0.293`), `V12` (`-0.251`) correlate most with `Class`; no direct business meaning without raw attributes (`R5`). |

*All chi-square, Cramér's V, Wilson confidence intervals, Mann-Whitney U, and Spearman figures are documented in [`Documentation/statistical_appendix.md`](Documentation/statistical_appendix.md).*

---

## 7. Recommendations, Estimated Impact & Timeline

All impact figures below are **projected, estimates based on stated assumptions** computed by [`Python/03_build_impact_and_excel_data.py`](Python/03_build_impact_and_excel_data.py). `R1` (`> 500`), `R2` (`100–500`), and `R3` (`0–10`) cover non-overlapping amount bands (`50 to 100` and `10 to 50` bands are excluded), so their estimates may be summed (`10,436.85 / 20,873.69 / 31,310.55` combined, **estimate**). Full cards live in [`Documentation/BA_Documents/08_recommendation_impact_plan.md`](Documentation/BA_Documents/08_recommendation_impact_plan.md).

| ID | Recommendation (Owner) | Problem & Baseline | Projected Impact (Low / Base / High, 2-day est.) | First Signal / Confirm | Input -> Output Metric |
|---|---|---|---|---|---|
| **R1** | Risk-ranked queue for `500+` (Fraud Ops Mgr) | `52.4%` of loss (`30,682.65`, `34` frauds, `268` checks/fraud) | `6,136.53` (`10.5%`) / `12,273.06` (`20.9%`) / `18,409.59` (`31.4%`), **estimate** | `4–21`d / `7–42`d (`10`d Base) | Reviews per fraud (`<=150`) -> `500+` fraud value rate |
| **R2** | Step-up auth for `100 to 500` (Card Product + Risk) | `21,052.28` fraud value (`91` frauds in `47,290` tx) | `4,210.46` (`7.2%`) / `8,420.91` (`14.4%`) / `12,631.37` (`21.6%`), **estimate** | `4–8`d / `7–16`d (`7`d Base) | Step-up completion (`>=90%`) -> `100–500` fraud value rate |
| **R3** | Automated velocity rules `0 to 10` + `99.99` (Fraud Ops Mgr) | `238` frauds (`449.31`) + `27` at `99.99` (`8.18%` rate) | `47.6 / 95.2 / 142.8` cases (`89.86 / 179.72 / 269.59`), **estimate** | `4`d / `7`d (1-wk cycle) | Repeat-burst block rate -> `0–10` fraud count |
| **R4** | Off-peak step-up after real timestamps (Risk Analytics) | Quietest 8 hrs: `99` frauds (`0.826%` vs `0.138%`) | `20.6 / 41.3 / 61.9` cases (`1,448 / 2,897 / 4,345`), **estimate** | `4–7`d / `7–13`d (`7`d Base) | Off-peak step-up share -> Off-peak fraud rate |
| **R5–R7** | Real-feature rules, Weekly WBR, Metadata capture (Analytics + IT) | Missing timestamps, card ID, merchant, cost fields | Operational enabler (`>=99%` field completeness) | `7`d / `14–30`d | Metadata completeness -> Alert precision & ROI readiness |

---

## 8. Dashboard Guide (Power BI & Excel)

- **Status:** **Power BI:** built (`PowerBI/Credit_Card_Fraud_Risk_Dashboard.pbix`, 3 existing pages; `Images/dashboard_page1.png` is out of date and needs manual re-export with slicers cleared; 3 new pages in `PAGE_SPEC.md` are planned). **Excel:** built (`Excel/Fraud_Risk_Workbook.xlsx`, `17` sheets, `0` PivotTables, `4` charts, `14/14` `PASS`).
- **How to use it:** In Power BI, clear both `Amount_Band` and `Time_Period` slicers first to view full totals, then filter `500+` or `0 to 10` to compare exposure vs case volume. In Excel `Impact_Calculator`, change the blue assumptions (`Scenario_Choice`, `Assumed_Daily_Tx_Vol`, `Assumed_Review_Cost`, `Assumed_Post_Catch_Recovery`) to recalculate net benefit and pilot days automatically.

### Power BI Dashboard (`PowerBI/Credit_Card_Fraud_Risk_Dashboard.pbix`)
Data cleaning and feature creation run in Python; Power BI loads `Data/fraud_cleaned.csv` directly.

| Page / Status | Business Question | Main KPIs / Visuals | Slicers / Inputs | Supports |
|---|---|---|---|---|
| **1. Overview** *(built in `.pbix`)* | What is overall fraud exposure and which amount band carries the most loss? | 5 KPI cards (`284K` tx, `473` frauds, `0.167%`, `58.59K`, `0.233%`), donut chart, Fraud Rate by Amount Band column chart | `Amount_Band`, `Time_Period` | Finding 1, Finding 6, `R1` |
| **2. Fraud Analysis** *(built in `.pbix`)* | How do elapsed-time spikes, frequency vs value, and top frauds behave? | `Fraud Rate by Elapsed Time` line, `Fraud Frequency vs Financial Impact` columns, `Transaction Amount Distribution`, `TOP 10 FRAUDULENT TRANSACTIONS` table | `Amount_Band`, `Time_Period` | Finding 2, Finding 3, Finding 5, `R3`, `R4` |
| **3. IR** *(built in `.pbix`; rename to `Insights & Risk Recommendations`)* | What are the headline findings and next actions? | 3 text boxes summarizing findings and 5 recommendations | None | `R1`–`R5` |
| **4. Threshold Decision** *(planned, `PAGE_SPEC.md`)* | Which cutoff (`>10` to `>500`) maximizes net benefit? | Threshold table + Net Benefit curve | `Param Daily Tx`, `Review Cost`, `Recovery Share` | `R1`, `R2` |
| **5. Recommendations & Impact** *(planned, `PAGE_SPEC.md`)* | What are Low/Base/High 2-day protection estimates? | Impact comparison bars + Pilot timeline table | Scenario selector | `R1`–`R4` |
| **6. WBR View** *(planned, `PAGE_SPEC.md`)* | Are input controls and output risk KPIs stable weekly? | WBR scorecard + exception flags | Elapsed period | `R6` |

![Power BI Fraud Analysis page showing elapsed-time spikes, frequency vs financial impact, amount distribution, and top 10 frauds](Images/dashboard_page2.png)

**Figure 4. Power BI Fraud Analysis Page (Page 2).** Shows elapsed-hour fraud peaks (`1.335%`–`1.556%`), frequency vs value (`0–10`: `50%` cases / `1%` value; `500+`: `7%` cases / `52%` value), amount stats, and top 10 frauds (`2,125.87` max), with `0 to 10` and `0 to 6 hrs` slicers highlighted. Supports `R1`, `R3`, `R4`.

### Excel Workbook Guide (`Excel/Fraud_Risk_Workbook.xlsx`)
Blue text on light-blue fill marks editable assumptions; `Impact_Calculator` includes a `Low / Base / High` scenario selector dropdown (`B5`).

| Sheet | Purpose | What to Look At |
|---|---|---|
| `README_Guide` | Navigation & colour rules | Sheet map, what-if rules, and colour legend |
| `Executive_Dashboard` | Headline KPIs and visual story | `5` live KPI cards + `4` embedded charts |
| `Analysis` | Formula-driven summary tables | Amount band, time period, thresholds, exact amounts, quiet hours |
| `Impact_Calculator` | What-if model & signature decision tool | Review-Cost vs Fraud-Loss Threshold Calculator + `R1`–`R4` scenario & pilot days |
| `Insights` | Decision-ready findings | Top `6` findings (`Insight / So what / Action / Confidence`) |
| `WBR_View` | Weekly business review scorecard | Input vs output KPIs with Green/Amber/Red thresholds |
| `Exceptions` | Exception alert queue | Flagged bands/hours exceeding risk thresholds |
| `Pilot_Scorecard` | 50/50 holdout pilot tracker | Sample size, duration, success & stop-loss rules |
| `Checks` | Automated reconciliation audit | `14` formula tests (`100% PASS`) |
| `Data_Notes` | Data lineage & caveats | Source, `1,081` duplicate removal, elapsed-time limit |
| `Data_*` (`7` sheets) | Aggregated CSV tables | `Data_KPIs`, `Data_Amount_Band`, `Data_Time_Period`, `Data_Thresholds`, `Data_Exact_Amounts`, `Data_Quiet_Hours`, `Data_Tx_Type` |

---

## 9. How to Read the Repo & Project Structure

```text
Card-Fraud-Risk-Analysis/
├── README.md
├── CHANGES.md
├── requirements.txt
├── Data/
│   ├── fraud_cleaned.csv                  (283,726 rows, Power BI ready)
│   ├── load_reconciliation.csv            (SQL pipeline load checks)
│   ├── fraud_kpi_summary.csv              (+ amount_band, time_period, tx_type, elapsed_hour, feature_summary, top_fraud)
│   ├── threshold_decision_scenarios.csv   (threshold decision table)
│   ├── recommendations_impact_summary.csv (Low/Base/High impact & pilot timing)
│   ├── wbr_metrics_baseline.csv           (WBR RAG baseline)
│   ├── stat_results/                      (outputs of statistical script)
│   ├── sql_results/                       (saved outputs of SQL queries + pipeline checks)
│   └── README.md
├── Python/
│   ├── Credit_Card_Fraud_Risk_Analytics.ipynb
│   ├── 02_statistical_and_threshold_analysis.py
│   ├── 03_build_impact_and_excel_data.py
│   ├── 04_build_fraud_excel.py
│   ├── 05_run_sql_pipeline_sqlite.py
│   └── verify_numbers.py
├── SQL/
│   ├── README.md                          (ETL flow & Mermaid diagram)
│   ├── 00_create_and_load.sql             & fraud_risk_analysis.sql (MySQL 8, 9 core queries)
│   └── 01_setup.sql .. 10_data_health.sql & 99_run_all.sql
├── Excel/
│   └── Fraud_Risk_Workbook.xlsx
├── PowerBI/
│   ├── Credit_Card_Fraud_Risk_Dashboard.pbix
│   ├── DATA_MODEL_AND_DAX.md
│   ├── PAGE_SPEC.md
│   ├── BUILD_CHECKLIST.md
│   ├── DAX_Measures.md
│   └── README.md
├── Documentation/
│   ├── statistical_appendix.md
│   ├── Credit_Card_Fraud_Project_Report.docx
│   ├── Credit_Card_Fraud_Project_Report.pdf
│   └── BA_Documents/                      (00, 01-06, 08-11, dive_deep_log, pilot_data_plan, interview_kit)
└── Images/                                (dashboard_page1-2.png + charts 01-12)
```

---

## 10. Limitations

- **Anonymised features (`V1`–`V28`):** PCA-transformed, so statistical signals (`V17`, `V14`, `V12`) cannot become business-readable rules directly.
- **Elapsed time, not clock time:** `Time` counts seconds from the first transaction (~48 hours), so low-traffic windows cannot be called "night".
- **No card ID, merchant, location, or cost fields:** Card testing and exact ROI are not directly observable; cost, recovery, and the `141,863` tx/day volume in `Excel/Fraud_Risk_Workbook.xlsx` are editable assumptions.
- **Short window & small sub-samples:** Only ~2 days and `473` fraud cases (`27`–`91` per 6-hour period), so all recommendations require a live holdout pilot first.

---

## 11. How to Reproduce

```bash
pip install -r requirements.txt
python Python/02_statistical_and_threshold_analysis.py
python Python/03_build_impact_and_excel_data.py
python Python/04_build_fraud_excel.py
python Python/05_run_sql_pipeline_sqlite.py
python Python/verify_numbers.py
```

- **Raw Kaggle data (optional full notebook run):** See [`Data/README.md`](Data/README.md) to download `creditcard.csv` and run `Python/Credit_Card_Fraud_Risk_Analytics.ipynb`.
- **SQL (MySQL 8):** Run [`SQL/99_run_all.sql`](SQL/99_run_all.sql) or [`SQL/00_create_and_load.sql`](SQL/00_create_and_load.sql) + [`SQL/fraud_risk_analysis.sql`](SQL/fraud_risk_analysis.sql).
- **Excel:** Open [`Excel/Fraud_Risk_Workbook.xlsx`](Excel/Fraud_Risk_Workbook.xlsx) and adjust blue cells on `Impact_Calculator`.

---

## 12. Documentation Links

- [`00_executive_narrative.md`](Documentation/BA_Documents/00_executive_narrative.md) — 1-page executive narrative
- [`01_business_context_and_domain.md`](Documentation/BA_Documents/01_business_context_and_domain.md) — Context, glossary, KPIs, stakeholders
- [`02_BRD_lite_and_user_stories.md`](Documentation/BA_Documents/02_BRD_lite_and_user_stories.md) — Requirements and user stories
- [`03_process_as_is_to_be.md`](Documentation/BA_Documents/03_process_as_is_to_be.md) — As-Is vs To-Be process flows
- [`04_risk_register_and_stakeholder_matrix.md`](Documentation/BA_Documents/04_risk_register_and_stakeholder_matrix.md) — Risks and stakeholder matrix
- [`05_business_impact_scenario.md`](Documentation/BA_Documents/05_business_impact_scenario.md) — Illustrative impact scenarios
- [`06_interview_prep_and_resume.md`](Documentation/BA_Documents/06_interview_prep_and_resume.md) & [`interview_kit.md`](Documentation/BA_Documents/interview_kit.md) — 2-min script, STAR stories, SQL Q&As, resume bullets
- [`08_recommendation_impact_plan.md`](Documentation/BA_Documents/08_recommendation_impact_plan.md) — Full recommendation cards & pilot designs
- [`09_metrics_and_wbr_view.md`](Documentation/BA_Documents/09_metrics_and_wbr_view.md) — Metric dictionary & WBR scorecard
- [`10_assumptions_and_decision_log.md`](Documentation/BA_Documents/10_assumptions_and_decision_log.md) — Analytical decisions & assumptions
- [`11_metric_catalogue_and_roadmap.md`](Documentation/BA_Documents/11_metric_catalogue_and_roadmap.md) — Metric catalogue, Now/Later roadmap & 30/60/90 plan
- [`dive_deep_log.md`](Documentation/BA_Documents/dive_deep_log.md) & [`pilot_data_plan.md`](Documentation/BA_Documents/pilot_data_plan.md) — Root-cause logs & 50/50 holdout plan
- [`statistical_appendix.md`](Documentation/statistical_appendix.md) — Chi-square, Wilson CIs, Mann-Whitney U, Spearman tests
- [`Credit_Card_Fraud_Project_Report.pdf`](Documentation/Credit_Card_Fraud_Project_Report.pdf) — Full written report
