# Power BI Desktop Build & Polish Checklist

Because Power BI `.pbix` visuals cannot be edited headlessly without Power BI Desktop, follow this checklist manually in Desktop after pulling `amazon-ba-upgrade`.

## Part A: Polish Existing Pages (1–3)
- [ ] Open `PowerBI/Credit_Card_Fraud_Risk_Dashboard.pbix` in Power BI Desktop.
- [ ] **Page 1 (`Overview`):** Rename card title `"Fraud Transaction"` to `"Fraud Transaction Value"`.
- [ ] **Page 1 (`Overview`):** Set Display units on `Total Transactions` card to `None` so it reads `283,726` instead of `284K`.
- [ ] **Page 1 (`Overview`):** Add note under Donut chart: `"Fraud is 0.167% (~1 in 600); slice is thin at scale"`.
- [ ] **Page 2 (`Fraud Analysis`):** Add subtitle under `Fraud Rate by Elapsed Time`: `"Time = elapsed hours since first transaction, not clock time"`.
- [ ] **Page 3 (`IR`):** Rename tab from `"IR"` to `"Insights & Risk Recommendations"`.
- [ ] Clear both slicers (`Amount_Band` and `Time_Period`) on Pages 1 and 2 and re-export `Images/dashboard_page1.png` and `Images/dashboard_page2.png` (so Page 1 screenshot matches `.pbix` Page 1).

## Part B: Build New Pages (4–6)
- [ ] Import `Data/threshold_decision_scenarios.csv`, `Data/recommendations_impact_summary.csv`, and `Data/wbr_metrics_baseline.csv`.
- [ ] Create What-If parameters (`Param Daily Tx`, `Param Review Cost`, `Param Recovery Share`) and measures from [`DATA_MODEL_AND_DAX.md`](DATA_MODEL_AND_DAX.md).
- [ ] Build **Page 4: Threshold Decision** per [`PAGE_SPEC.md`](PAGE_SPEC.md) and export `Images/dashboard_page4_threshold.png`.
- [ ] Build **Page 5: Recommendations and Impact** per [`PAGE_SPEC.md`](PAGE_SPEC.md) and export `Images/dashboard_page5_impact.png`.
- [ ] Build **Page 6: WBR View** per [`PAGE_SPEC.md`](PAGE_SPEC.md) and export `Images/dashboard_page6_wbr.png`.
- [ ] Save `.pbix` and validate Page 1 cards match `283,726` / `473` / `0.167%` / `58,591.39` / `0.233%`.
