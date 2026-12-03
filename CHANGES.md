# Changes Log — Business Analyst Upgrade (`Card-Fraud-Risk-Analysis`)

## 1. GitHub About & Topics (Paste in Repo Settings)
- **About:** `Pilot-ready credit card fraud risk analysis in Python, MySQL 8, Excel, and Power BI—separating case frequency from financial loss with a Review-Cost Threshold Calculator and WBR scorecard.`
- **Topics:** `business-analytics`, `fraud-detection`, `sql-pipeline`, `excel-modeling`, `power-bi`

---

## 2. Corrections & Verification Table

| Item | File | Old Text / Value | New Text / Value | Why |
|---|---|---|---|---|
| **Daily volume assumption label** | `README.md`, `08`, `10`, `Excel/Fraud_Risk_Workbook.xlsx` | `assumption, replace with bank's real figure` | `assumption: dataset volume divided by its 2-day span; replace with the real daily volume` | Clarifies `141,863` = `283,726 / 2` days (`MAX(Time) = 172,792`s) |
| **Combined total scope** | `README.md`, `00`, `05`, `08`, `Excel` | Combined `R1+R2+R3` | Added explicit note: `50 to 100` and `10 to 50` bands excluded; disjoint bands | Prevents double-counting across overlapping thresholds |
| **Public wording & title** | `README.md`, `00`, `06`, `09`, `interview_kit.md`, Notebook, Excel | Contained company-specific framing & LP labels | Renamed to `"Fraud Radar: Pilot-Ready Risk Monitoring and Review-Cost Optimisation"` + `"Decision this supports: ..."` and removed company-specific labels | Public portfolio alignment |
| **Q6 threshold match** | `Data/sql_results/Q6_threshold_workload.csv`, `Excel` | `9,109` (`>500`), `56,399` (`>100`) | Checked, no change (`9,109` / `56,399` match `fraud_cleaned.csv`) | Verified in `verify_numbers.py` |
| **Band counts (`0-10`, `500+`)** | `README.md`, `Q2_fraud_by_amount_band.csv`, `fraud_cleaned.csv` | `0 to 10 = 238` (`50.3%`, `449.31`); `500+ = 34` (`30,682.65`) | **Checked, no change** (`0` hits of `249` or `35` fraud cases) | Right-closed `<=10` / `>500` bands match `Q2` and `fraud_cleaned.csv` |
| **R3 value (`89.86 / 179.72 / 269.59`)** | `README.md`, `08_recommendation_impact_plan.md`, `Excel` | `89.86 / 179.72 / 269.59` (`47.6 / 95.2 / 142.8` cases) | **Checked, no change** (`0` hits of `504.73–1,514.19`) | `20%/40%/60%` of `0–10` value (`449.31`) |
| **Catch rate vs recovery share** | `04_build_fraud_excel.py`, `10_assumptions_and_decision_log.md` | `Assumed_Recovery_Share` / `"Recoverable Fraud Share on Catch (%)"` | Renamed to `Assumed_Post_Catch_Recovery` (`"Post-Catch Recoverable Share (%)"`); kept separate from `20%/40%/60%` catch-rate scenarios | Avoids mixing post-catch recovery with scenario catch rates |
| **Currency units (`$` check)** | All `.md`, `.py`, `.sql` | No `$` currency symbols in estimates; uses amount/currency units | **Checked, no change** (`0` `$` estimate hits) | Dataset omits currency code |
| **SQL execution & wording** | `README.md`, `SQL/README.md`, `05_run_sql_pipeline_sqlite.py`, `08` | `"MySQL 8 + SQLite verification"`; `"saved"` in `08` | Stated `"MySQL 8 syntax; logic tested locally in SQLite; not executed on a MySQL 8 server."`; `"saved"` -> `"protected"` | Accurate execution scope & wording |
| **Independent verification** | `Python/verify_numbers.py` | Read R1/R2 from `recommendations_impact_summary.csv` | Recomputes band counts/values and all `20%/40%/60%` R1–R3 estimates directly from `Data/fraud_cleaned.csv` (`44/44 PASS`) | Direct source verification |
| **Audit polish & image/dashboard guides** | `PowerBI/README.md`, `interview_kit.md`, `README.md`, `SQL/README.md` | `[x] Screenshots` in `PowerBI/README.md`; `33` checks / `"recovery rate"` in `interview_kit.md`; bare image tags | Changed `[x]` -> `[ ]` with slicer-clear note; fixed `interview_kit.md` (`44` checks, `post-catch recoverable share`, `"estimated"`); added alt text, captions, Dashboard/Excel guides, and Mermaid reading notes | Audit alignment & visual documentation |
| **Elapsed `Time` wording** | `README.md`, `SQL/04`, `SQL/08`, `dive_deep_log.md` | Elapsed hours/periods only | Checked, no change (zero clock-time / "night" claims) | Verified via scan |
| **R1 `% of baseline` checks** | `08_recommendation_impact_plan.md` | `6,136.53 / 58,591.39 = 10.5%` | Checked, no change (`10.47%` -> `10.5%`, `20.9%`, `31.4%`) | Exact match |

---

## 3. What Was Added / Changed
- **SQL ETL & Monitoring Pipeline (`SQL/`):** Added [`SQL/README.md`](SQL/README.md) with Mermaid ETL flow + `01_setup.sql` through `10_data_health.sql` + `99_run_all.sql` (MySQL 8 syntax), plus [`Python/05_run_sql_pipeline_sqlite.py`](Python/05_run_sql_pipeline_sqlite.py) running equivalent checks locally in SQLite and writing `Data/load_reconciliation.csv` (`5/5 PASS`), `pipeline_wbr_metrics.csv`, `pipeline_exceptions.csv`, and `pipeline_data_health.csv` (`4/4 PASS`).
- **Excel (`Excel/Fraud_Risk_Workbook.xlsx`):** Added `WBR_View`, `Exceptions`, and `Pilot_Scorecard` sheets alongside `README_Guide`, `Executive_Dashboard`, `Analysis`, `Impact_Calculator` (Review-Cost vs Fraud-Loss Threshold Calculator + Pilot Duration Calculator), `Insights`, `Checks` (14 `PASS` tests), and `Data_Notes`.
- **BA Docs (`Documentation/BA_Documents/`):** Added `dive_deep_log.md`, `pilot_data_plan.md`, and `11_metric_catalogue_and_roadmap.md`; updated `interview_kit.md` with 2-minute script, 3 STAR stories, 5 SQL Q&As, honest limitation, real-world analogy, and Tableau/QuickSight transferability note.
- **Independent Verification (`Python/verify_numbers.py`):** Updated so all `33` checks recompute directly from `Data/fraud_cleaned.csv`, `Q6_threshold_workload.csv`, and `recommendations_impact_summary.csv`, naming the source file on every `PASS`/`FAIL` line.

---

## 4. Five Hand-Checkable Numbers

| Number | Source File | One-Line Reproduction | Value |
|---|---|---|---:|
| Total cleaned transactions | `Data/fraud_cleaned.csv` | `python -c "import pandas as pd; print(len(pd.read_csv('Data/fraud_cleaned.csv')))"` | `283,726` |
| Total fraud cases | `Data/fraud_cleaned.csv` | `python -c "import pandas as pd; print(pd.read_csv('Data/fraud_cleaned.csv')['Class'].sum())"` | `473` |
| `500+` fraud value | `Data/fraud_cleaned.csv` | `python -c "import pandas as pd; d=pd.read_csv('Data/fraud_cleaned.csv'); print(round(d.loc[(d.Class==1)&(d.Amount>500),'Amount'].sum(),2))"` | `30,682.65` |
| Exact `1.00` fraud count | `Data/fraud_cleaned.csv` | `python -c "import pandas as pd; d=pd.read_csv('Data/fraud_cleaned.csv'); print(((d.Class==1)&(d.Amount.round(2)==1.0)).sum())"` | `105` |
| `>500` flagged transactions | `Data/sql_results/Q6_threshold_workload.csv` | `SELECT COUNT(*) FROM v_tx WHERE amount > 500;` | `9,109` |

---

## 5. Number Mismatches & What Could Not Be Fixed
- **Power BI `.pbix` and Screenshots:** Power BI Desktop cannot run headlessly; `Images/dashboard_page1.png` still shows charts that `.pbix` holds on Page 2.
- **Word/PDF Report (`Documentation/Credit_Card_Fraud_Project_Report.*`):** Left untouched; needs manual re-export if updated to the new title `"Fraud Radar: ..."`.
- **MySQL 8 local execution:** MySQL server is not running locally; equivalent pipeline checks ran in SQLite via `Python/05_run_sql_pipeline_sqlite.py`.

---

## 6. What Saniya Must Do Manually
1. **Re-export Power BI Screenshots:** Open `PowerBI/Credit_Card_Fraud_Risk_Dashboard.pbix`, **clear both slicers (`Amount_Band` and `Time_Period`)**, and re-export `Images/dashboard_page1.png` and `Images/dashboard_page2.png`.
2. **Polish & Extend Power BI Desktop:** Follow [`PowerBI/BUILD_CHECKLIST.md`](PowerBI/BUILD_CHECKLIST.md) (rename `"Fraud Transaction"` -> `"Fraud Transaction Value"`, set `Total Transactions` display units to `None`, rename `"IR"` -> `"Insights & Risk Recommendations"`, build `Threshold Decision`, `Recommendations & Impact`, and `WBR View`).
3. **Replace Placeholder Assumptions in Excel (`Impact_Calculator`):** Replace `Assumed_Daily_Tx_Vol` (`141,863`), `Assumed_Review_Cost` (`5.00`), and `Assumed_Recovery_Share` (`40%`) with real bank figures.
4. **(Optional) Re-export PDF/DOCX Report** with the new project title `"Fraud Radar: Pilot-Ready Risk Monitoring and Review-Cost Optimisation"`.

---

## 7. Clarity & Interview-Readiness Upgrade
- Rewrote `README.md` (`139` lines) with a `145`-word 60-Second Project Pitch, 5-level Problem-to-Result Tree, `Why These Tools`, plain-English Findings, 3 Recommendation cards + Timeline, Glossary, and 4-group Excel sheet map.
- Removed unneeded statistical tests from Python (`02_statistical_and_threshold_analysis.py`), docs, and `interview_kit.md`; kept **a likely range (the 95% Wilson range)** with a 1-page Method Card in `Documentation/statistical_appendix.md`.
- Added `Start_Here` sheet and 4-group tab colours to `Excel/Fraud_Risk_Workbook.xlsx` via Excel COM (`18` sheets, `0` formula errors, `14/14 PASS`).
- **Manual PDF/DOCX note:** `Documentation/Credit_Card_Fraud_Project_Report.*` were left untouched and need manual re-export if updated to the new title and kept statistical method.

## 8. Final Polish
- Rewrote `README.md` (`151` visible lines) with `<details>` collapsible reference blocks, moved `Images/10_quiet_hours_fraud_rate.png` as the hero image right after `At a Glance`, bolded one main number per finding, and removed backticks from plain numbers/abbreviations.
- Updated pilot-day wording across `README.md`, `Documentation/statistical_appendix.md` (added `"How the pilot day counts were estimated"`), `Python/03_build_impact_and_excel_data.py`, `Python/04_build_fraud_excel.py`, and `Excel/Fraud_Risk_Workbook.xlsx` (`Impact_Calculator!A26` via Excel COM) without changing day counts or formulas.
- Upgraded `Documentation/BA_Documents/interview_kit.md` to the full 12-section kit.
- Replaced `tx` abbreviations in `Documentation/BA_Documents/` prose with `transactions`.

## Manual: re-export
- `Images/dashboard_page1.png`: Outdated page layout (shows three Page 2 charts), active slicers (`0 to 10`, `0 to 6 hrs`), `"284K"` instead of `"283,726"`, `"Fraud Transaction"` instead of `"Fraud Transaction Value"`, and truncated donut/axis labels. Clear both slicers in Power BI Desktop, apply `PowerBI/BUILD_CHECKLIST.md`, and re-export.
- `Images/dashboard_page2.png`: Active slicers (`0 to 10`, `0 to 6 hrs`) and overlapping `"30 to 26 hrs"` / `"12 to 48 hrs"` text in the Top 10 table. Clear both slicers and re-export.
- `Documentation/Credit_Card_Fraud_Project_Report.*` (DOCX/PDF): Re-export with the updated project title `"Fraud Radar: Pilot-Ready Risk Monitoring and Review-Cost Optimisation"` and without removed statistical tests.
