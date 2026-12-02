"""
05_run_sql_pipeline_sqlite.py
-----------------------------
MySQL 8 syntax; logic tested locally in SQLite; not executed on a MySQL 8 server.
This script runs the equivalent SQL pipeline logic in SQLite against
Data/fraud_cleaned.csv and saves real outputs to Data/load_reconciliation.csv
and Data/sql_results/.

Run from the repo root:
    python Python/05_run_sql_pipeline_sqlite.py
"""
import os
import sqlite3

import pandas as pd

DATA_DIR = "Data"
SQL_OUT = os.path.join(DATA_DIR, "sql_results")


def main():
    df = pd.read_csv(os.path.join(DATA_DIR, "fraud_cleaned.csv"))
    conn = sqlite3.connect(":memory:")
    df.to_sql("fact_transactions", conn, index=False, if_exists="replace")

    # 1. Load reconciliation (mirrors SQL/03_validate_load.sql)
    rec_sql = """
    SELECT 'row_count_clean' AS check_name, 283726 AS expected_val, COUNT(*) AS actual_val,
           CASE WHEN COUNT(*) = 283726 THEN 'PASS' ELSE 'FAIL' END AS status
    FROM fact_transactions
    UNION ALL
    SELECT 'fraud_count_clean', 473, SUM(Class),
           CASE WHEN SUM(Class) = 473 THEN 'PASS' ELSE 'FAIL' END
    FROM fact_transactions
    UNION ALL
    SELECT 'null_amount_or_class', 0, SUM(CASE WHEN Amount IS NULL OR Class IS NULL THEN 1 ELSE 0 END),
           CASE WHEN SUM(CASE WHEN Amount IS NULL OR Class IS NULL THEN 1 ELSE 0 END) = 0 THEN 'PASS' ELSE 'FAIL' END
    FROM fact_transactions
    UNION ALL
    SELECT 'min_amount_non_negative', 0, MIN(Amount),
           CASE WHEN MIN(Amount) >= 0 THEN 'PASS' ELSE 'FAIL' END
    FROM fact_transactions
    UNION ALL
    SELECT 'max_elapsed_seconds_approx_48h', 172792, MAX(Time),
           CASE WHEN MAX(Time) BETWEEN 172700 AND 172900 THEN 'PASS' ELSE 'FAIL' END
    FROM fact_transactions;
    """
    rec_df = pd.read_sql_query(rec_sql, conn)
    rec_df.to_csv(os.path.join(DATA_DIR, "load_reconciliation.csv"), index=False)

    # 2. WBR metrics across 6-hour periods (mirrors SQL/06_wbr_metrics.sql)
    wbr_sql = """
    WITH period_kpi AS (
        SELECT Time_Period_Order AS period_order,
               Time_Period AS time_period,
               COUNT(*) AS transactions,
               SUM(Class) AS fraud_cases,
               ROUND(100.0 * SUM(Class) / COUNT(*), 3) AS fraud_rate_pct,
               ROUND(100.0 * SUM(CASE WHEN Class = 1 THEN Amount ELSE 0 END) / SUM(Amount), 3) AS fraud_value_rate_pct
        FROM fact_transactions
        GROUP BY Time_Period_Order, Time_Period
    )
    SELECT period_order, time_period, transactions, fraud_cases, fraud_rate_pct,
           ROUND(fraud_rate_pct - LAG(fraud_rate_pct) OVER (ORDER BY period_order), 3) AS pop_change_pts,
           ROUND(AVG(fraud_rate_pct) OVER (ORDER BY period_order ROWS BETWEEN 3 PRECEDING AND CURRENT ROW), 3) AS trailing_4p_avg_pct,
           fraud_value_rate_pct
    FROM period_kpi
    ORDER BY period_order;
    """
    wbr_df = pd.read_sql_query(wbr_sql, conn)
    wbr_df.to_csv(os.path.join(SQL_OUT, "pipeline_wbr_metrics.csv"), index=False)

    # 3. Exceptions (mirrors SQL/07_exceptions.sql)
    exc_sql = """
    WITH band_stats AS (
        SELECT Amount_Band AS segment,
               COUNT(*) AS transactions,
               SUM(Class) AS fraud_cases,
               ROUND(100.0 * SUM(Class) / COUNT(*), 3) AS fraud_rate_pct,
               ROUND(SUM(CASE WHEN Class = 1 THEN Amount ELSE 0 END), 2) AS fraud_value
        FROM fact_transactions
        GROUP BY Amount_Band
    )
    SELECT segment, transactions, fraud_cases, fraud_rate_pct, fraud_value,
           CASE WHEN segment IN ('500+', '0 to 10') THEN 'Fraud Operations Manager'
                WHEN segment = '100 to 500' THEN 'Card Product Manager'
                ELSE 'Risk Analytics Team' END AS owner,
           CASE WHEN fraud_rate_pct > 0.25 THEN 'HIGH RATE: Priority queue / velocity cap'
                WHEN fraud_value > 15000 THEN 'HIGH EXPOSURE: Enable step-up auth'
                ELSE 'WATCH' END AS action_required
    FROM band_stats
    WHERE fraud_rate_pct > 0.167 OR fraud_value > 15000
    ORDER BY fraud_value DESC;
    """
    exc_df = pd.read_sql_query(exc_sql, conn)
    exc_df.to_csv(os.path.join(SQL_OUT, "pipeline_exceptions.csv"), index=False)

    # 4. Data health checks (mirrors SQL/10_data_health.sql)
    health_sql = """
    SELECT 'clean_row_count_283726' AS check_name, COUNT(*) AS actual_value,
           CASE WHEN COUNT(*) = 283726 THEN 'PASS' ELSE 'FAIL' END AS status FROM fact_transactions
    UNION ALL
    SELECT 'fraud_case_count_473', SUM(Class),
           CASE WHEN SUM(Class) = 473 THEN 'PASS' ELSE 'FAIL' END FROM fact_transactions
    UNION ALL
    SELECT 'zero_negative_amounts', SUM(CASE WHEN Amount < 0 THEN 1 ELSE 0 END),
           CASE WHEN SUM(CASE WHEN Amount < 0 THEN 1 ELSE 0 END) = 0 THEN 'PASS' ELSE 'FAIL' END FROM fact_transactions
    UNION ALL
    SELECT 'band_coverage_complete', SUM(CASE WHEN Amount_Band IS NULL THEN 1 ELSE 0 END),
           CASE WHEN SUM(CASE WHEN Amount_Band IS NULL THEN 1 ELSE 0 END) = 0 THEN 'PASS' ELSE 'FAIL' END FROM fact_transactions;
    """
    health_df = pd.read_sql_query(health_sql, conn)
    health_df.to_csv(os.path.join(SQL_OUT, "pipeline_data_health.csv"), index=False)

    print("Load reconciliation:\n", rec_df.to_string(index=False))
    print("\nExceptions:\n", exc_df.to_string(index=False))
    print("\nData health:\n", health_df.to_string(index=False))


if __name__ == "__main__":
    main()
