-- 08_dive_deep.sql (MySQL 8)
-- Business question: Why does 99.83% accuracy mislead, and do quiet elapsed hours reflect steady fraud arrival?

-- Check A: Naive all-legitimate accuracy vs 0% fraud recall
SELECT ROUND(100.0 * SUM(CASE WHEN is_fraud = 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS naive_accuracy_pct,
       0.0 AS fraud_recall_pct
FROM fraud_mart.fact_transactions;

-- Check B: Exact 1.00 and 99.99 card-testing / exact-amount clusters
SELECT CASE WHEN amount = 1.00 THEN 'Exactly 1.00'
            WHEN amount = 0.00 THEN 'Exactly 0.00'
            WHEN amount = 99.99 THEN 'Exactly 99.99'
            ELSE 'Other' END AS exact_group,
       COUNT(*) AS transactions,
       SUM(is_fraud) AS fraud_cases,
       ROUND(100.0 * SUM(is_fraud) / COUNT(*), 3) AS fraud_rate_pct
FROM fraud_mart.fact_transactions
GROUP BY CASE WHEN amount = 1.00 THEN 'Exactly 1.00'
              WHEN amount = 0.00 THEN 'Exactly 0.00'
              WHEN amount = 99.99 THEN 'Exactly 99.99'
              ELSE 'Other' END;
