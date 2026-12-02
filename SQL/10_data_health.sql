-- 10_data_health.sql (MySQL 8)
-- Business question: Do all data-quality and reconciliation checks pass at 100%?

CREATE OR REPLACE VIEW fraud_mart.data_health_checks AS
SELECT 'clean_row_count_283726' AS check_name,
       COUNT(*) AS actual_value,
       CASE WHEN COUNT(*) = 283726 THEN 'PASS' ELSE 'FAIL' END AS status
FROM fraud_mart.fact_transactions
UNION ALL
SELECT 'fraud_case_count_473',
       SUM(is_fraud),
       CASE WHEN SUM(is_fraud) = 473 THEN 'PASS' ELSE 'FAIL' END
FROM fraud_mart.fact_transactions
UNION ALL
SELECT 'zero_negative_amounts',
       SUM(CASE WHEN amount < 0 THEN 1 ELSE 0 END),
       CASE WHEN SUM(CASE WHEN amount < 0 THEN 1 ELSE 0 END) = 0 THEN 'PASS' ELSE 'FAIL' END
FROM fraud_mart.fact_transactions
UNION ALL
SELECT 'band_coverage_complete',
       SUM(CASE WHEN amount_band IS NULL THEN 1 ELSE 0 END),
       CASE WHEN SUM(CASE WHEN amount_band IS NULL THEN 1 ELSE 0 END) = 0 THEN 'PASS' ELSE 'FAIL' END
FROM fraud_mart.fact_transactions;
