# SQL Data Pipeline — Fraud Radar

Plain-English flow from raw file to weekly monitoring and pilot scorecards (MySQL 8 syntax; logic tested locally in SQLite; not executed on a MySQL 8 server — `Python/05_run_sql_pipeline_sqlite.py` saves outputs to `Data/`).

```mermaid
flowchart LR
    A["creditcard.csv / fraud_cleaned.csv"] --> B["01_setup & 02_load_raw (raw_transactions)"]
    B --> C["03_validate_load (load_reconciliation.csv)"]
    C --> D["04_clean_staging (dedup 1,081 exact rows -> stg_transactions)"]
    D --> E["05_build_mart (fact_transactions + dim_amount_band + dim_time_period)"]
    E --> F["06_wbr_metrics & 07_exceptions & 08_dive_deep"]
    E --> G["09_pilot_scorecard & 10_data_health"]
```

*How to read this diagram: Follow left-to-right from raw CSV ingestion (`01`–`02`), load reconciliation (`03`), and deduplication (`04`) into the star mart (`05`) that feeds monitoring and pilot views (`06`–`10`).*

| Script | Purpose |
|---|---|
| `00_create_and_load.sql` / `fraud_risk_analysis.sql` | Original 1-table setup and 9 analytical queries (`Q1`–`Q9`) |
| `01_setup.sql` | Create `raw`, `staging`, and `mart` schemas/tables + `etl_run_log` |
| `02_load_raw.sql` | Load source CSV unchanged via `LOAD DATA LOCAL INFILE` |
| `03_validate_load.sql` | Reconcile row count (`283,726` clean / `284,807` raw), nulls, min/max amounts, fraud count (`473`) |
| `04_clean_staging.sql` | Log and remove exact 31-column duplicates (`1,081` rows, `19` frauds) and tag bands |
| `05_build_mart.sql` | Fact view `mart.fact_transactions` + dimension views (`dim_amount_band`, `dim_time_period`) |
| `06_wbr_metrics.sql` | Window-by-window monitoring metrics with `LAG()` period-over-period change and trailing 4-window avg |
| `07_exceptions.sql` | Same-day exception alerts where fraud rate or `500+` share breaches baseline thresholds |
| `08_dive_deep.sql` | Queries backing `dive_deep_log.md` (accuracy trap & quiet-hours volume separation) |
| `09_pilot_scorecard.sql` | Baseline vs empty pilot columns for 50/50 holdout tracking |
| `10_data_health.sql` | `data_health_checks` view with `PASS` / `FAIL` and overall pass rate |
| `99_run_all.sql` | Master MySQL 8 orchestration script logging each step into `etl_run_log` |
