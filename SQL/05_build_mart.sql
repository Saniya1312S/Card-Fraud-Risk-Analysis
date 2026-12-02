-- 05_build_mart.sql (MySQL 8)
-- Business question: How do we expose a clean fact view joined to amount-band and time-period dimensions?

CREATE OR REPLACE VIEW fraud_mart.dim_amount_band AS
SELECT '0 to 10' AS amount_band, 1 AS band_order, 'Automated velocity rules' AS control_tier UNION ALL
SELECT '10 to 50', 2, 'Standard monitoring' UNION ALL
SELECT '50 to 100', 3, 'Standard monitoring' UNION ALL
SELECT '100 to 500', 4, 'Step-up authentication' UNION ALL
SELECT '500+', 5, 'Risk-ranked analyst queue';

CREATE OR REPLACE VIEW fraud_mart.dim_time_period AS
SELECT '0 to 6 hrs' AS time_period, 1 AS period_order UNION ALL
SELECT '6 to 12 hrs', 2 UNION ALL
SELECT '12 to 18 hrs', 3 UNION ALL
SELECT '18 to 24 hrs', 4 UNION ALL
SELECT '24 to 30 hrs', 5 UNION ALL
SELECT '30 to 36 hrs', 6 UNION ALL
SELECT '36 to 42 hrs', 7 UNION ALL
SELECT '42 to 48 hrs', 8;

CREATE OR REPLACE VIEW fraud_mart.fact_transactions AS
SELECT s.time_sec, s.elapsed_hour, s.amount, s.is_fraud, s.amount_band,
       b.band_order, b.control_tier, s.time_period, p.period_order
FROM fraud_staging.stg_transactions s
JOIN fraud_mart.dim_amount_band b ON s.amount_band = b.amount_band
JOIN fraud_mart.dim_time_period p ON s.time_period = p.time_period;
