-- 03_validate_load.sql (MySQL 8)
-- Business question: Do loaded row counts, fraud counts, nulls, and amount bounds match verified source expectations?

SELECT 'row_count_clean' AS check_name, 283726 AS expected_val, COUNT(*) AS actual_val,
       CASE WHEN COUNT(*) = 283726 THEN 'PASS' ELSE 'FAIL' END AS status
FROM fraud_raw.raw_transactions
UNION ALL
SELECT 'fraud_count_clean', 473, SUM(`Class`),
       CASE WHEN SUM(`Class`) = 473 THEN 'PASS' ELSE 'FAIL' END
FROM fraud_raw.raw_transactions
UNION ALL
SELECT 'null_amount_or_class', 0, SUM(CASE WHEN `Amount` IS NULL OR `Class` IS NULL THEN 1 ELSE 0 END),
       CASE WHEN SUM(CASE WHEN `Amount` IS NULL OR `Class` IS NULL THEN 1 ELSE 0 END) = 0 THEN 'PASS' ELSE 'FAIL' END
FROM fraud_raw.raw_transactions
UNION ALL
SELECT 'min_amount_non_negative', 0, MIN(`Amount`),
       CASE WHEN MIN(`Amount`) >= 0 THEN 'PASS' ELSE 'FAIL' END
FROM fraud_raw.raw_transactions
UNION ALL
SELECT 'max_elapsed_seconds_approx_48h', 172792, MAX(`Time`),
       CASE WHEN MAX(`Time`) BETWEEN 172700 AND 172900 THEN 'PASS' ELSE 'FAIL' END
FROM fraud_raw.raw_transactions;
