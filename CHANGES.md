# Documentation and Accuracy Changes

This document records the documentation fixes and adjustments made in the `readme-fixes` branch.

## 1. What was changed

### README.md
- **Project Disclaimer:** Added a disclaimer line near the top: *"Learning project on a public Kaggle dataset, not work done for a bank."*
- **SQL Badge & Dialect:** Updated the SQL badge from `MySQL | SQLite` to `MySQL 8` because query Q8 uses `FLOOR`, which stock SQLite lacks.
- **Section 6 (Tools used):** Clarified in the tools table that SciPy is used only in `Python/02_statistical_and_threshold_analysis.py`, not in the Google Colab notebook (`Credit_Card_Fraud_Risk_Analytics.ipynb`).
- **Section 7 (Analysis workflow):** Added the note: *"Data cleaning and feature creation were done in Python. Power BI loads the cleaned CSV, so no Power Query transformations are used."*
- **Section 9, Finding 6:** Added clarification on the multiplier bases: *"2.2x is versus the overall rate (0.373% vs 0.167%); 2.3x in the statistics table is versus all other transactions (0.373% vs 0.160%)."*
- **Section 9, Finding 12:** Added exact amount pattern verified against `Data/stat_results/stat_exact_amount_pattern.csv`: *"exactly 99.99 is 27 frauds (5.7% of fraud) vs 0.11% of genuine transactions, a 8.18% fraud rate at that amount;"*.
- **Section 12 (Power BI dashboard):** Rewrote the dashboard page breakdown table after reading `Report/Layout` from `PowerBI/Credit_Card_Fraud_Risk_Dashboard.pbix`. Removed "Fraud Frequency vs Financial Impact", "Fraud Rate by Elapsed Time", and "Transaction Amount Distribution" from Page 1 (Overview) and confirmed they reside on Page 2 (Fraud Analysis).

### PowerBI/README.md
- **Page Table Formatting:** Moved the row for `| 3. Insights & Risk Recommendations | Key findings and 5 headline recommendations (text) |` inside the markdown table so it renders properly instead of floating below text.
- **Page Visuals Alignment:** Updated Page 1 and Page 2 descriptions to match the true visual contents of `Credit_Card_Fraud_Risk_Dashboard.pbix`.
- **Polish Checklist:** Added a note indicating that screenshots must be re-exported with both slicers (`Amount_Band` and `Time_Period`) cleared. Left the remaining checklist items unticked for Power BI Desktop polish.

### SQL/fraud_risk_analysis.sql
- **Header:** Updated file header from `(works in MySQL 8+ and SQLite 3.25+)` to `(MySQL 8)`.

---

## 2. What could not be fixed autonomously

- **Dashboard Screenshots:** `Images/dashboard_page1.png` and `Images/dashboard_page2.png` cannot be re-rendered without Power BI Desktop.
- **PBIX Internal Modifications:** Visual formatting and card label tweaks in `PowerBI/Credit_Card_Fraud_Risk_Dashboard.pbix` require Power BI Desktop.

---

## 3. What Tara must do manually

1. **Re-export Dashboard Screenshots:**
   - In Power BI Desktop, open `PowerBI/Credit_Card_Fraud_Risk_Dashboard.pbix`.
   - Ensure both slicers (`Amount_Band` and `Time_Period`) are cleared on both pages.
   - Export Page 1 to `Images/dashboard_page1.png` and Page 2 to `Images/dashboard_page2.png`.
   - *Reason:* `Images/dashboard_page1.png` currently shows "Fraud Frequency vs Financial Impact", "Fraud Rate by Elapsed Time", and "Transaction Amount Distribution" on Page 1, but the saved `.pbix` has them placed on Page 2.
2. **Complete Power BI Desktop Polish Checklist:**
   - Rename the card titled "Fraud Transaction" to "Fraud Transaction Value".
   - Set Display units to "None" on the Total Transactions card (showing 283,726 instead of 284K).
   - Address the donut chart slice visibility / add explanatory note.
   - Add note under *Fraud Rate by Elapsed Time* explaining that Time represents elapsed hours.
   - Rename page tab "IR" to "Insights & Risk Recommendations".
