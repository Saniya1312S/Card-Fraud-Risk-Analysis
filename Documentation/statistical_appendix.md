# Statistical Appendix — Fraud Radar

All confidence-range figures below are computed by [`Python/02_statistical_and_threshold_analysis.py`](../Python/02_statistical_and_threshold_analysis.py) from `Data/fraud_cleaned.csv`. This project keeps **one** statistical method: the **95% Wilson confidence range** for small groups.

---

## Method Card: 95% Wilson Confidence Range

### 1. What It Is
A 95% Wilson confidence range gives a realistic low-to-high band for a fraud rate when the number of fraud cases in a group is small.

### 2. How It Works (with Worked Example)
Instead of treating a small group's rate as exact, the Wilson formula widens the range when sample size is small and keeps bounds safely between `0%` and `100%`. In words: start with the observed fraud share, adjust slightly toward `50%` based on sample size, and add or subtract a margin scaled by `1.96` standard errors.

- **Worked example (`500+` band vs all other transactions):**
  - `500+` band: `34` fraud cases in `9,109` transactions = **`0.373%`**. With only `34` cases, the true rate could be a little lower or higher; the 95% Wilson range says it is likely between **`0.267%` and `0.521%`**.
  - All other transactions (`<= 500`): `439` fraud cases in `274,617` transactions = **`0.160%`** (95% Wilson range **`0.146%` to `0.176%`**).
  - Exact `99.99` group: `27` fraud cases in `330` transactions = **`8.18%`** (smaller group -> wider range, so treat exact-amount spikes as patterns to test with velocity rules).

### 3. Why We Used It Here
Fraud is rare (`473` cases out of `283,726` transactions = `0.167%`). A small band like `500+` (`34` frauds) or `99.99` (`27` frauds) needs a confidence band so we know whether a spike is likely real or just small-sample noise.

### 4. What It Showed
- The `500+` band (`0.267%` to `0.521%`) sits clearly above all other transactions (`0.146%` to `0.176%`) — about `2.3` times higher.
- The `0 to 10` band (`238` frauds in `99,821` transactions = `0.238%`, range `0.210%` to `0.271%`) is also well above the `10 to 50` trough (`0.061%`, range `0.047%` to `0.079%`).

### 5. What It Does Not Tell Us
A Wilson confidence range measures sampling uncertainty on this 2-day dataset; it does not prove cause and effect or replace a controlled `50/50` holdout pilot.
