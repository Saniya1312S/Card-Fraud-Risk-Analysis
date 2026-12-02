-- 06_wbr_metrics.sql (MySQL 8)
-- Business question: How do fraud rate and fraud value rate move across elapsed 6-hour windows with WoW/PoP lag and trailing 4-window average?

WITH period_kpi AS (
    SELECT period_order,
           time_period,
           COUNT(*) AS transactions,
           SUM(is_fraud) AS fraud_cases,
           ROUND(100.0 * SUM(is_fraud) / COUNT(*), 3) AS fraud_rate_pct,
           ROUND(100.0 * SUM(CASE WHEN is_fraud = 1 THEN amount ELSE 0 END) / SUM(amount), 3) AS fraud_value_rate_pct
    FROM fraud_mart.fact_transactions
    GROUP BY period_order, time_period
)
SELECT period_order,
       time_period,
       transactions,
       fraud_cases,
       fraud_rate_pct,
       ROUND(fraud_rate_pct - LAG(fraud_rate_pct) OVER (ORDER BY period_order), 3) AS pop_change_pts,
       ROUND(AVG(fraud_rate_pct) OVER (ORDER BY period_order ROWS BETWEEN 3 PRECEDING AND CURRENT ROW), 3) AS trailing_4p_avg_pct,
       fraud_value_rate_pct
FROM period_kpi
ORDER BY period_order;
