# Interview Kit — Credit Card Fraud & Transaction Risk Analysis

> Prepared for Business Analyst / Product Analyst interviews (Amazon-style: Working Backwards, Dive Deep, Earn Trust, Input vs Output Metrics).

---

## 1. 30-Second Pitch

> "Fraud is rare—only `0.167%` of transactions (`473` of `283,726`)—so standard accuracy (`99.83%`) hides real losses. By separating case frequency from financial exposure, I found that small transactions (`0 to 10`) drive `50.3%` of fraud cases (including `22.2%` at exactly `1.00`, fitting card-testing) for under `1%` of the money, while `500+` holds `52.4%` of fraud value (`30,682.65`) in `3.2%` of volume. I recommended a three-tier control policy—risk-ranked queue above `500`, step-up authentication for `100 to 500`, and automated velocity rules below `10`—and estimated it could protect about `10,400` to `31,300` over a two-day window, verified via a holdout pilot."

---

## 2. Two-Minute Story (STAR Format)

- **Situation:** A card issuer loses money and customer trust to fraud, but at `473` frauds across `283,726` cleaned transactions (`0.167%`), blanket reviews waste analyst capacity and block genuine cardholders.
- **Task:** Measure where fraud frequency and financial loss concentrate, identify actionable control thresholds, and build a monitoring framework and impact estimate without inventing missing cost data.
- **Action:**
  1. Cleaned `284,807` ULB Kaggle rows by removing `1,081` exact 31-column duplicates (`19` frauds) and audited zero missing values.
  2. Built Python EDA + `9` MySQL 8 cross-check queries + statistical validation (`Python/02_statistical_and_threshold_analysis.py`) + a 3-page Power BI `.pbix` dashboard + an Excel Threshold Cost-Benefit Calculator (`Excel/Fraud_Risk_Workbook.xlsx`).
  3. Separated small-ticket card-testing patterns (`1.00`, `0.00`, `99.99`) from high-value exposure (`500+`), and tested whether low-traffic periods had genuine risk (`0.826%` in quietest 8 elapsed hours vs `0.138%` elsewhere) rather than a denominator quirk.
- **Result (Estimated):** Showed that blanket review above `500` takes `268` checks per fraud found, so I designed a risk-ranked queue above `500`, step-up authentication for `100 to 500`, and automated velocity rules below `10`. I estimated that stopping `20% / 40% / 60%` across these disjoint tiers would protect `10,437 / 20,874 / 31,311` over a two-day window (`17.8% / 35.6% / 53.4%` of fraud value), and designed a `10`-day 50/50 holdout pilot (`80%` power at dataset volume) to confirm the `500+` queue before rollout.

---

## 3. Five Likely Follow-Up Questions & Model Answers

1. **Q: Why did you not build a machine-learning classifier?**
   - **A:** Two reasons. First, the goal was operational triage and stakeholder KPI reporting, not black-box scoring. Second, `V1`–`V28` are anonymised PCA components, so a tree or logistic model cannot produce business-readable rules like "step-up above 100" or "velocity cap on repeated 1.00 charges". A precision-recall baseline model is the logical Phase 2 once raw merchant/card fields are logged.
2. **Q: How did you verify the quiet-hours spike wasn't just fewer genuine transactions in the denominator?**
   - **A:** I picked the 8 quietest hours strictly by transaction volume (not fraud rate) and tested hourly Spearman correlation. Fraud *count* barely correlates with traffic ($\rho = 0.17$, not significant), while fraud *rate* rises sharply as traffic drops ($\rho = -0.33$): `20.9%` of fraud (`99` cases) sits in `4.2%` of traffic (`0.826%` vs `0.138%`). Because `Time` is elapsed seconds, I explicitly refused to label them "night" until real timestamps are captured.
3. **Q: Why didn't you calculate ROI?**
   - **A:** The Kaggle dataset has no currency unit, analyst review cost, or chargeback recovery table. Rather than inventing fake costs, I built an editable Review-Cost vs Fraud-Loss Threshold Calculator in `Excel/Fraud_Risk_Workbook.xlsx` where every cost and volume input is highlighted in blue and labelled as an assumption for the bank to replace.
4. **Q: How did you avoid double-counting impact across recommendations?**
   - **A:** SQL Q6 evaluates cumulative rules (`> 100` includes `> 500`). For impact sizing, I split the tiers into disjoint bands: R1 (`> 500` = `30,682.65`), R2 (`100 to 500` = `21,052.28`), and R3 (`0 to 10` = `449.31`). That keeps the combined `10,437 / 20,874 / 31,311` estimate honest and additive.
5. **Q: How would you know if your recommendation worked in production?**
   - **A:** I track leading input metrics weekly in the WBR (`500+` queue SLA compliance `>= 95%`, reviews per fraud found `<= 150`, step-up completion `>= 90%`) alongside lagging output metrics (`Fraud Rate %`, `Fraud Value Rate %`) in a 50/50 holdout pilot running at least `7` to `10` days with clear stop rules if customer drop-off exceeds `3%`.

---

## 4. What Went Wrong / What I Would Do Differently

1. **Screenshot sync:** Early Power BI screenshots (`Images/dashboard_page1.png`) showed three charts that were later moved to Page 2 in `.pbix`; checking `Report/Layout` caught the mismatch and flagged the manual re-export needed.
2. **Elapsed time vs clock time:** Initial intuition tempted "late-night risk" framing, which I caught and corrected to "low-traffic elapsed window" because `Time` has no wall-clock anchor.
3. **Cost & card-ID gap:** Without card IDs or review costs, card-testing velocity and net ROI can only be framed as patterns and editable what-if formulas; in a real team I would request those two fields in Week 1 discovery.

---

## 5. Resume Bullets (Estimation & Pilot Framing)

- Analyzed `283,726` card transactions (`473` frauds) in Python, MySQL 8, and Power BI, showing `500+` transactions carry `52.4%` of fraud value (`30,682.65`) while `0 to 10` holds `50.3%` of cases (`238`) including `22.2%` at `1.00`.
- Built an interactive Excel Review-Cost vs Fraud-Loss Threshold Calculator and Pilot Duration model, estimating that tiered controls (`500+` queue, `100–500` step-up, `0–10` velocity) could protect `20,874` (`35.6%` of baseline fraud value) under a `40%` catch assumption.
- Designed an Amazon-style WBR metric framework and 50/50 holdout validation plan separating leading input controls (`reviews/fraud`, `step-up pass rate`) from output risk KPIs (`fraud rate`, `fraud value rate`).

---

## 6. Amazon Leadership Principles Mapping

1. **Dive Deep:** Audited `284,807` rows, caught `1,081` exact 31-column duplicates (`19` frauds), and tested whether the `0.826%` quiet-hours spike was a denominator artifact vs constant fraud arrival (`Spearman` check on hourly volume vs count). Also caught that `Images/dashboard_page1.png` disagreed with the `.pbix` `Report/Layout` JSON.
2. **Earn Trust:** Refused to claim "nighttime fraud" without wall-clock timestamps, refused to confirm "card testing" without card IDs ("fits the pattern"), and separated disjoint bands (`>500` vs `100–500`) so projected savings are never double-counted or presented as actual results.
3. **Bias for Action (with Guardrails):** Rather than waiting for perfect ML features (`V1`–`V28` are anonymised), turned observed amount thresholds (`SQL Q6`) into an immediately usable Risk-Cost Calculator and holdout pilot design with explicit customer-friction stop rules.
