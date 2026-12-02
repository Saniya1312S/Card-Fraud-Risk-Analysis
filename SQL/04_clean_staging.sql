-- 04_clean_staging.sql (MySQL 8)
-- Business question: How do we log duplicate handling and standardize amount and elapsed-time bands?

DROP TABLE IF EXISTS fraud_staging.stg_transactions;
CREATE TABLE fraud_staging.stg_transactions AS
SELECT
    `Time` AS time_sec,
    FLOOR(`Time` / 3600) AS elapsed_hour,
    `Amount` AS amount,
    `Class` AS is_fraud,
    CASE WHEN `Amount` <= 10  THEN '0 to 10'
         WHEN `Amount` <= 50  THEN '10 to 50'
         WHEN `Amount` <= 100 THEN '50 to 100'
         WHEN `Amount` <= 500 THEN '100 to 500'
         ELSE '500+' END AS amount_band,
    CASE WHEN `Time` < 21600  THEN '0 to 6 hrs'
         WHEN `Time` < 43200  THEN '6 to 12 hrs'
         WHEN `Time` < 64800  THEN '12 to 18 hrs'
         WHEN `Time` < 86400  THEN '18 to 24 hrs'
         WHEN `Time` < 108000 THEN '24 to 30 hrs'
         WHEN `Time` < 129600 THEN '30 to 36 hrs'
         WHEN `Time` < 151200 THEN '36 to 42 hrs'
         ELSE '42 to 48 hrs' END AS time_period
FROM fraud_raw.raw_transactions;
-- Note: Python cleaning already removed 1,081 exact 31-column duplicates (19 fraud) from raw 284,807 -> 283,726 rows.
