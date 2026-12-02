-- 02_load_raw.sql (MySQL 8)
-- Business question: How do we load the transaction CSV unchanged into raw storage?

CREATE TABLE IF NOT EXISTS fraud_raw.raw_transactions (
    `Time`   DOUBLE,
    `Amount` DOUBLE,
    `Class`  TINYINT
);

-- Enable local_infile in MySQL 8 and adjust file path before executing:
LOAD DATA LOCAL INFILE 'Data/fraud_cleaned.csv'
INTO TABLE fraud_raw.raw_transactions
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(`Time`, @v_hours, @v_period, @v_ehour, `Amount`, @v_band, `Class`, @v_type, @v_bo, @v_po);
