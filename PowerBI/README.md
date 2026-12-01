# Power BI folder

Contains **`Credit_Card_Fraud_Risk_Dashboard.pbix`** (open with Power BI Desktop; GitHub cannot preview `.pbix` files). Extended specs and checklists:
- [`DATA_MODEL_AND_DAX.md`](DATA_MODEL_AND_DAX.md) (tables, relationships, DAX measures with plain-English meanings)
- [`PAGE_SPEC.md`](PAGE_SPEC.md) (existing pages plus new Threshold Decision, Recommendations & Impact, and WBR View page specs)
- [`BUILD_CHECKLIST.md`](BUILD_CHECKLIST.md) (step-by-step build and polish checklist in Power BI Desktop)
- [`DAX_Measures.md`](DAX_Measures.md) (original measure reference and validation figures)

## Pages in the current `.pbix`

| Page | Contents |
|---|---|
| 1. Overview | 5 KPI cards, Fraud vs Legitimate donut, Fraud Rate by Transaction Amount, slicers `Amount_Band` and `Time_Period` |
| 2. Fraud Analysis | Fraud Rate by Elapsed Time, Fraud Frequency vs Financial Impact, Transaction Amount Distribution, Top 10 Fraudulent Transactions, same two slicers |
| 3. Insights & Risk Recommendations | Key findings and 5 headline recommendations (text) |

Screenshots of pages 1 and 2 are in `Images/` (`dashboard_page1.png`, `dashboard_page2.png`). Note: `Images/dashboard_page1.png` was captured before charts moved to Page 2, so re-export both screenshots with both slicers (`Amount_Band` and `Time_Period`) cleared.

## Planned new pages (see `PAGE_SPEC.md`)
- **4. Threshold Decision:** Review-cost vs fraud-loss trade-off across thresholds (10, 50, 100, 200, 500) using `Data/threshold_decision_scenarios.csv`.
- **5. Recommendations and Impact:** Low / Base / High projected value protected and pilot duration using `Data/recommendations_impact_summary.csv`.
- **6. WBR View (Weekly Business Review):** Input vs output metrics and Red / Amber / Green thresholds using `Data/wbr_metrics_baseline.csv`.

## Small polish checklist (about 15 minutes in Power BI Desktop)
These were found by reading the saved file. Tick them off, save, and re-export the screenshots in `Images/`.

- [ ] **Card title:** the card showing 58.59K is titled "Fraud Transaction". Rename to **"Fraud Transaction Value"** so it matches the README and KPI table.
- [ ] **Total Transactions card** shows "284K". Set Display units to **None** so it shows **283,726** (the number the README, SQL and Python all use).
- [ ] **Donut chart:** fraud is only 0.17%, so the fraud slice is invisible and its label reads "0K". Replace with a card, or keep it and add a note: "fraud is 1 in 600".
- [ ] **Elapsed-time note:** add a small text box under *Fraud Rate by Elapsed Time*: "Time = hours since the first transaction, not clock time."
- [ ] **Page 3 name:** the page tab is called "IR". Rename to **Insights & Risk Recommendations**. In the text box, add "1." before "Fraud is rare" so the numbering is consistent.
- [x] **Screenshots:** updated `Images/dashboard_page1.png` and `Images/dashboard_page2.png` with the latest dashboard design. If you change the report again, re-export both so they stay in sync with the `.pbix`.
- [ ] *(Optional)* Add a chart of **hourly transactions vs fraud rate** (from `Data/stat_results/stat_hourly_volume_and_fraud.csv`) to show the quiet-hours finding on the dashboard.
