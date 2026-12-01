-- 01_setup.sql (MySQL 8)
-- Business question: How do we separate raw ingestion, staging cleanup, and mart reporting?

CREATE DATABASE IF NOT EXISTS fraud_raw;
CREATE DATABASE IF NOT EXISTS fraud_staging;
CREATE DATABASE IF NOT EXISTS fraud_mart;

CREATE TABLE IF NOT EXISTS fraud_mart.etl_run_log (
    run_id       INT AUTO_INCREMENT PRIMARY KEY,
    script_name  VARCHAR(64) NOT NULL,
    started_at   DATETIME    NOT NULL,
    finished_at  DATETIME    NOT NULL,
    status       VARCHAR(16) NOT NULL,
    rows_affected BIGINT     NOT NULL
);
