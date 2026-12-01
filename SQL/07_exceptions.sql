-- 07_exceptions.sql (MySQL 8)
-- Business question: Which segments breach baseline fraud-rate or workload thresholds and require same-day action?

WITH band_stats AS (
    SELECT amount_band,
           control_tier,
           COUNT(*) AS transactions,
           SUM(is_fraud) AS fraud_cases,
           ROUND(100.0 * SUM(is_fraud) / COUNT(*), 3) AS fraud_rate_pct,
           ROUND(SUM(CASE WHEN is_fraud = 1 THEN amount ELSE 0 END), 2) AS fraud_value
    FROM fraud_mart.fact_transactions
    GROUP BY amount_band, control_tier
)
SELECT amount_band AS segment,
       transactions,
       fraud_cases,
       fraud_rate_pct,
       fraud_value,
       CASE WHEN amount_band = '500+' THEN 'Fraud Operations Manager'
            WHEN amount_band = '0 to 10' THEN 'Fraud Operations Manager'
            WHEN amount_band = '100 to 500' THEN 'Card Product Manager'
            ELSE 'Risk Analytics Team' END AS owner,
       CASE WHEN fraud_rate_pct > 0.25 THEN 'HIGH RATE: Activate priority queue / velocity cap'
            WHEN fraud_value > 15000 THEN 'HIGH EXPOSURE: Enable step-up auth'
            ELSE 'WATCH' END AS action_required
FROM band_stats
WHERE fraud_rate_pct > 0.167 OR fraud_value > 15000
ORDER BY fraud_value DESC;
