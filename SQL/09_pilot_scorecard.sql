-- 09_pilot_scorecard.sql (MySQL 8)
-- Business question: How do we track baseline vs pilot holdout performance for the 500+ risk-ranked queue?

CREATE OR REPLACE VIEW fraud_mart.pilot_scorecard_view AS
SELECT '500+ Risk-Ranked Queue' AS pilot_name,
       COUNT(*) AS baseline_tx,
       SUM(is_fraud) AS baseline_fraud_cases,
       ROUND(100.0 * SUM(is_fraud) / COUNT(*), 3) AS baseline_fraud_rate_pct,
       ROUND(SUM(CASE WHEN is_fraud = 1 THEN amount ELSE 0 END), 2) AS baseline_fraud_value,
       ROUND(1.0 * COUNT(*) / NULLIF(SUM(is_fraud), 0), 1) AS baseline_reviews_per_fraud,
       NULL AS pilot_control_fraud_value,
       NULL AS pilot_treatment_fraud_value,
       NULL AS pilot_reviews_per_fraud,
       'PENDING PILOT' AS decision_status
FROM fraud_mart.fact_transactions
WHERE amount_band = '500+';
