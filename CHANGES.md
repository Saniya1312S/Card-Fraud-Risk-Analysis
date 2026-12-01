# Changes Log — Business Analyst Upgrade (`Card-Fraud-Risk-Analysis`)

## 1. What Was Changed

### Phase 0 Accuracy Fixes
- **`README.md`:** Added `"Learning project on a public Kaggle dataset, not work done for a bank."`, updated SQL badge to `MySQL 8` (Q8 uses `FLOOR`), clarified SciPy is used only in `Python/02_statistical_and_threshold_analysis.py`, and aligned Section 7 Power BI page table to `Report/Layout` inside `PowerBI/Credit_Card_Fraud_Risk_Dashboard.pbix`.
- **`SQL/fraud_risk_analysis.sql`:** Updated file header dialect note to `(MySQL 8)`.
- **`PowerBI/README.md`:** Placed `3. Insights & Risk Recommendations` row inside the markdown table, aligned Page 1–2 contents with `.pbix` `Report/Layout`, and documented planned Pages 4–6.

### Business Analyst Upgrade (Sections 4, 5, 7A)
- **`README.md`:** Restructured with Table of Contents, 5-line Executive Summary, Mermaid Business Problem Tree, Top 6 findings in `Insight / So what / Action / Confidence` format (including standalone card-testing finding), non-overlapping Impact & Timeline table, honest limitations, and links to all BA docs. Moved chi-square, Cramér's V, Wilson CIs, Mann-Whitney U, and Spearman statistics to [`Documentation/statistical_appendix.md`](Documentation/statistical_appendix.md).
- **`Python/03_build_impact_and_excel_data.py`:** Generated reproducible CSVs (`Data/threshold_decision_scenarios.csv`, `Data/recommendations_impact_summary.csv`, `Data/wbr_metrics_baseline.csv`) using disjoint amount bands (`>500`, `100–500`, `0–10`) and two-proportion pilot-duration calculations (minimum 7-day cycle).
- **`Excel/Fraud_Risk_Workbook.xlsx` (built by `Python/04_build_fraud_excel.py`):** Added formula-driven workbook using aggregated tables in `Data/`, featuring `README_Guide`, `Executive_Dashboard` (5 KPI cards + 4 charts), `Analysis` (`SUMIFS` / `INDEX-MATCH` tables), `Impact_Calculator` (Low/Base/High dropdown, **Review-Cost vs Fraud-Loss Threshold Calculator**, and Pilot Duration Calculator), `Insights`, `Checks` (14 formula tests), and `Data_Notes`.
- **`Python/verify_numbers.py`:** Added automated verification script recomputing 32 headline numbers directly from `Data/fraud_cleaned.csv` (`32/32 PASS`).
- **`Documentation/BA_Documents/`:** Added `00_executive_narrative.md`, `08_recommendation_impact_plan.md`, `09_metrics_and_wbr_view.md`, `10_assumptions_and_decision_log.md`, and `interview_kit.md`; updated `01`–`06` for consistency.
- **`PowerBI/`:** Added `DATA_MODEL_AND_DAX.md`, `PAGE_SPEC.md`, and `BUILD_CHECKLIST.md` (covering Threshold Decision, Recommendations & Impact, and WBR View).

---

## 2. Number Mismatches / Verification Notes
- All 32 headline KPIs and SQL Q1–Q9 results reconcile across `Data/fraud_cleaned.csv`, `Data/sql_results/`, `Data/stat_results/`, and `README.md`.
- Note on `<= 1.00` fraud share: exact value is `171 / 473 = 36.15%` (`36.2%`, holding `131.56` = `0.22%` of fraud value), previously rounded to `36%` and `0.2%` in earlier README prose. Updated to `36.2%` for consistency with `stat_summary.txt`.
- Impact estimation scope note: `05_business_impact_scenario.md` previously only quantified `500+` (`6,137 / 12,273 / 18,410`). Now `R1` (`500+`), `R2` (`100–500`), and `R3` (`0–10`) are sized on disjoint tiers so totals add cleanly without double-counting.

---

## 3. What Could Not Be Fixed Autonomously
- **Power BI `.pbix` and Screenshots:** Power BI Desktop cannot run headlessly here, so `Credit_Card_Fraud_Risk_Dashboard.pbix`, `Images/dashboard_page1.png`, and `Images/dashboard_page2.png` were not modified.
- **Word/PDF Report (`Documentation/Credit_Card_Fraud_Project_Report.*`):** Left untouched from the original version; new Amazon-style BA docs sit in `Documentation/BA_Documents/`.

---

## 4. What Saniya Must Do Manually
1. **Re-export Power BI Screenshots:** Open `PowerBI/Credit_Card_Fraud_Risk_Dashboard.pbix` in Power BI Desktop, **clear both slicers (`Amount_Band` and `Time_Period`)**, and re-export `Images/dashboard_page1.png` and `Images/dashboard_page2.png` (current `dashboard_page1.png` shows charts that the `.pbix` holds on Page 2).
2. **Polish & Extend Power BI Desktop:** Follow [`PowerBI/BUILD_CHECKLIST.md`](PowerBI/BUILD_CHECKLIST.md) to rename `"Fraud Transaction"` -> `"Fraud Transaction Value"`, set `Total Transactions` display units to `None` (`283,726`), rename Page `"IR"` -> `"Insights & Risk Recommendations"`, and build Pages 4–6 (`Threshold Decision`, `Recommendations & Impact`, `WBR View`).
3. **Replace Placeholder Assumptions in Excel (`Excel/Fraud_Risk_Workbook.xlsx` -> `Impact_Calculator`):** Replace the blue assumption cells (`Assumed_Daily_Tx_Vol = 141,863`, `Assumed_Review_Cost = 5.00`, `Assumed_Recovery_Share = 40%`) with real bank figures before presenting in a business case.
