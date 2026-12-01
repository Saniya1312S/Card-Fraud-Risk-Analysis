# Statistical Appendix — Credit Card Fraud & Transaction Risk Analysis

All statistical checks below are produced by [`Python/02_statistical_and_threshold_analysis.py`](../Python/02_statistical_and_threshold_analysis.py) on `Data/fraud_cleaned.csv` (`283,726` transactions, `473` fraud cases, `25,102,001.68` total value, `58,591.39` fraud value). Saved outputs live in `Data/stat_results/`.

---

## 1. Overall Fraud Rate (95% Wilson Confidence Interval)

| Metric | Value | 95% Wilson Confidence Interval | Interpretation |
|---|---:|---|---|
| Fraud rate | `0.167%` (`473 / 283,726`) | `0.152%` to `0.182%` | Narrow interval due to large sample (`283,726` rows) |

---

## 2. Fraud Rate by Amount Band (Chi-Square & Wilson CIs)

Source: `Data/stat_results/stat_rate_by_amount_band.csv`

| Amount Band | Transactions | Fraud Cases | Fraud Rate % | 95% Wilson CI |
|---|---:|---:|---:|---|
| `0 to 10` | 99,821 | 238 | `0.238%` | `0.210%` to `0.271%` |
| `10 to 50` | 90,327 | 55 | `0.061%` | `0.047%` to `0.079%` |
| `50 to 100` | 37,179 | 55 | `0.148%` | `0.114%` to `0.192%` |
| `100 to 500` | 47,290 | 91 | `0.192%` | `0.157%` to `0.236%` |
| `500+` | 9,109 | 34 | `0.373%` | `0.267%` to `0.521%` |

- **Chi-square across bands:** $\chi^2 = 117.6$, $\text{dof} = 4$, $p = 1.71 \times 10^{-24}$, Cramér's $V = 0.020$.
- **500+ vs all other transactions (2x2 chi-square):** `500+` = `0.373%` (`0.267%` to `0.521%`, `34 / 9,109`) vs all others = `0.160%` (`0.146%` to `0.176%`, `439 / 274,617`); **2.3x higher** ($\chi^2 = 24.1$, $p = 9.0 \times 10^{-7}$). Confidence intervals do not overlap.
- **Note on Cramér's V:** $V = 0.020$ is small because fraud is rare (`0.167%`); amount alone is a useful triage band, not a standalone classifier.

---

## 3. Fraud Rate by Elapsed 6-Hour Period

Source: `Data/stat_results/stat_rate_by_time_period.csv` (`Time` is seconds elapsed from the first transaction, not clock time).

| Elapsed Period | Transactions | Fraud Cases | Fraud Rate % | 95% Wilson CI |
|---|---:|---:|---:|---|
| `0 to 6 hrs` | 12,296 | 55 | `0.447%` | `0.344%` to `0.582%` |
| `6 to 12 hrs` | 34,897 | 91 | `0.261%` | `0.212%` to `0.320%` |
| `12 to 18 hrs` | 46,731 | 71 | `0.152%` | `0.120%` to `0.192%` |
| `18 to 24 hrs` | 50,312 | 55 | `0.109%` | `0.084%` to `0.142%` |
| `24 to 30 hrs` | 11,546 | 60 | `0.520%` | `0.404%` to `0.668%` |
| `30 to 36 hrs` | 35,746 | 27 | `0.076%` | `0.052%` to `0.110%` |
| `36 to 42 hrs` | 49,390 | 62 | `0.126%` | `0.098%` to `0.161%` |
| `42 to 48 hrs` | 42,808 | 52 | `0.121%` | `0.093%` to `0.159%` |

- **Chi-square across periods:** $\chi^2 = 201.9$, $\text{dof} = 7$, $p = 4.64 \times 10^{-40}$, Cramér's $V = 0.027$.
- **Caution:** Each period contains `27` to `91` fraud cases, producing wider confidence intervals.

---

## 4. Quietest 8 Hours vs Other 40 Hours (Denominator Check)

Source: `Data/stat_results/stat_quiet_hours.csv` and `Data/stat_results/stat_hourly_volume_and_fraud.csv`.

The 8 lowest-volume elapsed hours (`[2, 3, 4, 5, 26, 27, 28, 29]`, selected strictly by transaction count, not fraud count) sit exactly 24 hours apart.

| Hour Group | Transactions | Fraud Cases | Fraud Rate % | Share of Tx | Share of Fraud |
|---|---:|---:|---:|---:|---:|
| Quietest 8 hours | 11,987 | 99 | `0.826%` | `4.2%` | `20.9%` |
| Other 40 hours | 271,739 | 374 | `0.138%` | `95.8%` | `79.1%` |

- **2x2 chi-square:** `6.0x` higher fraud rate in quietest 8 hours ($\chi^2 = 326.8$, $p = 4.9 \times 10^{-73}$).
- **Spearman correlation (hourly volume vs fraud count):** $\rho = 0.17$, $p = 0.26$ (fraud count does not drop proportionally with genuine traffic).
- **Spearman correlation (hourly volume vs fraud rate):** $\rho = -0.33$, $p = 0.02$ (busier hours show lower fraud rates).

---

## 5. Transaction Amount Comparison (Mann-Whitney U)

| Metric | Fraud (`n = 473`) | Legitimate (`n = 283,253`) |
|---|---:|---:|
| Median amount | `9.82` | `22.00` |
| Mean amount | `123.87` | `88.41` |
| P25 / P75 / P90 | `1.00 / 105.89 / 348.65` | `5.67 / 77.46 / 203.00` |

- **Mann-Whitney U test:** $p = 2.69 \times 10^{-5}$. Common-language effect size = `44.4%` (a random fraud amount is larger than a random legitimate amount only `44.4%` of the time, confirming typical fraud is smaller even though a few large cases lift the mean).

---

## 6. Exact-Amount Pattern & Value Concentration

Source: `Data/stat_results/stat_exact_amount_pattern.csv`

| Exact Amount | Fraud Cases | % of Fraud Cases | % of Genuine Tx | Fraud Rate at Exact Amount |
|---|---:|---:|---:|---:|
| `1.00` | 105 | `22.2%` | `4.75%` | `0.77%` |
| `0.00` | 25 | `5.3%` | `0.63%` | `1.38%` |
| `99.99` | 27 | `5.7%` | `0.11%` | `8.18%` |

- Frauds $\le 1.00$: `171` cases (`36.2%` of fraud cases) holding `131.56` (`0.22%` of fraud value).
- Top 5 fraud transactions: `8,232.20` (`14.1%` of fraud value); top 10% of fraud cases hold `61.6%` of fraud value.

---

## 7. Anonymised Feature Correlation Summary (`V1`–`V28`)

Source: `Data/fraud_feature_summary.csv` (top 5 by absolute Pearson correlation with `Class`; PCA-transformed, no direct business meaning):

| Rank | Feature | Correlation with `Class` | Mean (Legitimate) | Mean (Fraud) | Direction |
|---:|---|---:|---:|---:|---|
| 1 | `V17` | `-0.313` | `0.011` | `-6.463` | Lower in fraud |
| 2 | `V14` | `-0.293` | `0.012` | `-6.836` | Lower in fraud |
| 3 | `V12` | `-0.251` | `0.009` | `-6.103` | Lower in fraud |
| 4 | `V10` | `-0.207` | `0.008` | `-5.453` | Lower in fraud |
| 5 | `V16` | `-0.187` | `0.008` | `-4.001` | Lower in fraud |
