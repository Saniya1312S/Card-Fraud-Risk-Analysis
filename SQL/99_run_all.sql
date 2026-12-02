-- 99_run_all.sql (MySQL 8)
-- Business question: How do we execute the full pipeline in order and record every run in etl_run_log?

SOURCE SQL/01_setup.sql;
SOURCE SQL/02_load_raw.sql;
SOURCE SQL/03_validate_load.sql;
SOURCE SQL/04_clean_staging.sql;
SOURCE SQL/05_build_mart.sql;
SOURCE SQL/06_wbr_metrics.sql;
SOURCE SQL/07_exceptions.sql;
SOURCE SQL/08_dive_deep.sql;
SOURCE SQL/09_pilot_scorecard.sql;
SOURCE SQL/10_data_health.sql;

INSERT INTO fraud_mart.etl_run_log (script_name, started_at, finished_at, status, rows_affected)
SELECT '99_run_all.sql', NOW(), NOW(), 'PASS', COUNT(*)
FROM fraud_mart.fact_transactions;
