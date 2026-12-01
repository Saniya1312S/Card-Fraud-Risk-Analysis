"""
verify_numbers.py
-----------------
Recomputes every headline figure in README.md directly from Data/fraud_cleaned.csv
(plus Q6 threshold and R1/R2 impact checks), naming the exact source file on every
PASS or FAIL line.

Run from the repo root:
    python Python/verify_numbers.py
"""
import os
import sys

import pandas as pd


def check(label, source_file, actual, expected, tol=0.05):
    ok = abs(actual - expected) <= tol
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] ({source_file}) {label}: actual={actual}, expected={expected}")
    return ok


def main():
    src_clean = os.path.join("Data", "fraud_cleaned.csv")
    src_q6 = os.path.join("Data", "sql_results", "Q6_threshold_workload.csv")
    src_rec = os.path.join("Data", "recommendations_impact_summary.csv")

    df = pd.read_csv(src_clean)
    q6 = pd.read_csv(src_q6)
    rec = pd.read_csv(src_rec)

    fr = df[df["Class"] == 1]
    lg = df[df["Class"] == 0]
    total_tx = len(df)
    total_fraud = int(df["Class"].sum())
    total_val = float(df["Amount"].sum())
    fraud_val = float(fr["Amount"].sum())

    b0_10 = df[df["Amount"] <= 10]
    b100_500 = df[(df["Amount"] > 100) & (df["Amount"] <= 500)]
    b500 = df[df["Amount"] > 500]
    gt100 = df[df["Amount"] > 100]

    df["hour"] = (df["Time"] // 3600).astype(int)
    hourly = df.groupby("hour").agg(tx=("Class", "size"), fraud=("Class", "sum")).reset_index()
    quiet_hours = hourly.nsmallest(8, "tx")["hour"].tolist()
    q_df = df[df["hour"].isin(quiet_hours)]
    o_df = df[~df["hour"].isin(quiet_hours)]

    fr_amt = fr["Amount"].round(2)
    amt_99 = df[df["Amount"].round(2) == 99.99]

    results = [
        check("Total cleaned transactions", src_clean, total_tx, 283726, 0),
        check("Total fraud cases", src_clean, total_fraud, 473, 0),
        check("Legitimate transactions", src_clean, len(lg), 283253, 0),
        check("Overall fraud rate %", src_clean, round(100 * total_fraud / total_tx, 3), 0.167, 0.001),
        check("Total transaction value", src_clean, round(total_val, 2), 25102001.68, 0.05),
        check("Fraud transaction value", src_clean, round(fraud_val, 2), 58591.39, 0.05),
        check("Fraud value rate %", src_clean, round(100 * fraud_val / total_val, 3), 0.233, 0.001),
        check("Median fraud amount", src_clean, round(float(fr["Amount"].median()), 2), 9.82, 0.01),
        check("Median legitimate amount", src_clean, round(float(lg["Amount"].median()), 2), 22.00, 0.01),
        check("Average fraud amount", src_clean, round(float(fr["Amount"].mean()), 2), 123.87, 0.02),
        check("Max fraud amount", src_clean, round(float(fr["Amount"].max()), 2), 2125.87, 0.01),
        check("0-10 share of fraud cases %", src_clean, round(100 * b0_10["Class"].sum() / total_fraud, 1), 50.3, 0.1),
        check("0-10 share of fraud value %", src_clean, round(100 * b0_10.loc[b0_10["Class"] == 1, "Amount"].sum() / fraud_val, 1), 0.8, 0.1),
        check("500+ transactions", src_clean, len(b500), 9109, 0),
        check("500+ fraud cases", src_clean, int(b500["Class"].sum()), 34, 0),
        check("500+ fraud rate %", src_clean, round(100 * b500["Class"].mean(), 3), 0.373, 0.001),
        check("500+ fraud value", src_clean, round(float(b500.loc[b500["Class"] == 1, "Amount"].sum()), 2), 30682.65, 0.05),
        check("500+ share of fraud value %", src_clean, round(100 * b500.loc[b500["Class"] == 1, "Amount"].sum() / fraud_val, 1), 52.4, 0.1),
        check(">100 share of fraud value %", src_clean, round(100 * gt100.loc[gt100["Class"] == 1, "Amount"].sum() / fraud_val, 1), 88.3, 0.1),
        check("100-500 fraud value", src_clean, round(float(b100_500.loc[b100_500["Class"] == 1, "Amount"].sum()), 2), 21052.28, 0.05),
        check("Quiet 8 hrs fraud cases", src_clean, int(q_df["Class"].sum()), 99, 0),
        check("Quiet 8 hrs fraud share %", src_clean, round(100 * q_df["Class"].sum() / total_fraud, 1), 20.9, 0.1),
        check("Quiet 8 hrs tx share %", src_clean, round(100 * len(q_df) / total_tx, 1), 4.2, 0.1),
        check("Quiet 8 hrs fraud rate %", src_clean, round(100 * q_df["Class"].mean(), 3), 0.826, 0.001),
        check("Other 40 hrs fraud rate %", src_clean, round(100 * o_df["Class"].mean(), 3), 0.138, 0.001),
        check("Exact 1.00 fraud count", src_clean, int((fr_amt == 1.00).sum()), 105, 0),
        check("Exact 1.00 fraud share %", src_clean, round(100 * (fr_amt == 1.00).mean(), 1), 22.2, 0.1),
        check("Exact 0.00 fraud count", src_clean, int((fr_amt == 0.00).sum()), 25, 0),
        check("Exact 99.99 fraud rate %", src_clean, round(100 * amt_99["Class"].mean(), 2), 8.18, 0.02),
        check("<= 1.00 fraud share %", src_clean, round(100 * (fr_amt <= 1.00).mean(), 1), 36.2, 0.1),
        check("Q6 >500 flagged tx matches 500+ count", src_q6, int(q6[q6["amount_above"] == 500]["transactions_flagged"].iloc[0]), len(b500), 0),
        check("R1 Base estimate (40% of 500+)", src_rec, float(rec[(rec["rec_id"] == "R1") & (rec["scenario"] == "Base")]["projected_fraud_value_protected_2day_est"].iloc[0]), 12273.06, 0.05),
        check("R2 Base estimate (40% of 100-500)", src_rec, float(rec[(rec["rec_id"] == "R2") & (rec["scenario"] == "Base")]["projected_fraud_value_protected_2day_est"].iloc[0]), 8420.91, 0.05),
    ]

    passed = sum(results)
    print(f"\nSummary: {passed}/{len(results)} checks PASSED.")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
