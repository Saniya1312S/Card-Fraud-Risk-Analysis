"""
03_build_impact_and_excel_data.py
---------------------------------
Builds reproducible summary CSVs for the threshold-decision calculator,
recommendation impact scenarios (Low / Base / High), pilot duration estimates,
and Weekly Business Review (WBR) baseline thresholds.

Run from the repo root:
    python Python/03_build_impact_and_excel_data.py
"""
import math
import os

import pandas as pd

DATA_DIR = "Data"
STAT_DIR = os.path.join(DATA_DIR, "stat_results")


def two_proportion_days(p1, stop_share, daily_band_tx, z_alpha=1.96, z_beta=0.84):
    """Estimate total days needed for a 50/50 holdout pilot (80% power, 95% confidence, min 7-day cycle)."""
    p2 = p1 * (1.0 - stop_share)
    if p1 <= 0 or stop_share <= 0 or daily_band_tx <= 0:
        return None
    n_per_arm = ((z_alpha + z_beta) ** 2) * (p1 * (1 - p1) + p2 * (1 - p2)) / ((p1 - p2) ** 2)
    stat_days = math.ceil((2 * n_per_arm) / daily_band_tx)
    return max(7, stat_days)


def main():
    # Load cleaned transactions and precomputed threshold table
    df = pd.read_csv(os.path.join(DATA_DIR, "fraud_cleaned.csv"))
    thr = pd.read_csv(os.path.join(STAT_DIR, "stat_threshold_table.csv"))

    total_tx = len(df)
    total_fraud = int(df["Class"].sum())
    total_fraud_value = float(df.loc[df["Class"] == 1, "Amount"].sum())
    window_days = 2.0  # Data spans 47.998 elapsed hours (~2 days)

    # 1. Threshold decision baseline table (for Excel & Power BI Threshold Decision page)
    thr_rows = []
    for _, row in thr.iterrows():
        cutoff = int(str(row["rule"]).replace("Amount > ", ""))
        flagged_2d = int(row["transactions_flagged"])
        fraud_2d = int(row["fraud_cases_caught"])
        val_covered_2d = float(df.loc[(df["Amount"] > cutoff) & (df["Class"] == 1), "Amount"].sum())
        thr_rows.append({
            "threshold_amount": cutoff,
            "rule_label": row["rule"],
            "tx_flagged_2day": flagged_2d,
            "tx_flagged_per_day_at_data_vol": round(flagged_2d / window_days, 1),
            "pct_of_all_tx": round(float(row["pct_of_all_transactions"]), 2),
            "fraud_cases_caught_2day": fraud_2d,
            "pct_of_fraud_cases": round(float(row["pct_of_fraud_cases"]), 2),
            "fraud_value_covered_2day": round(val_covered_2d, 2),
            "fraud_value_per_day_at_data_vol": round(val_covered_2d / window_days, 2),
            "pct_of_fraud_value": round(float(row["pct_of_fraud_value"]), 2),
            "flagged_per_fraud_found": round(float(row["flagged_per_fraud_found"]), 1),
        })
    thr_out = pd.DataFrame(thr_rows)
    thr_out.to_csv(os.path.join(DATA_DIR, "threshold_decision_scenarios.csv"), index=False)

    # 2. Recommendation impact scenarios (non-overlapping scopes where applicable)
    # Rec 1: 500+ band (9,109 tx, 34 fraud, 30,682.65 fraud value)
    b500 = df[df["Amount"] > 500]
    p_500 = float(b500["Class"].mean())
    v_500 = float(b500.loc[b500["Class"] == 1, "Amount"].sum())
    n_500 = len(b500)

    # Rec 2: 100 to 500 band incremental to Rec 1 (47,290 tx, 91 fraud, 21,052.28 fraud value)
    b100_500 = df[(df["Amount"] > 100) & (df["Amount"] <= 500)]
    p_100_500 = float(b100_500["Class"].mean())
    v_100_500 = float(b100_500.loc[b100_500["Class"] == 1, "Amount"].sum())
    n_100_500 = len(b100_500)

    # Rec 3: Small-band & exact-amount velocity target (0 to 10 band: 99,821 tx, 238 fraud, 449.31 value;
    # plus exact 99.99 pattern: 330 tx, 27 fraud, 2,699.73 value)
    b0_10 = df[df["Amount"] <= 10]
    p_0_10 = float(b0_10["Class"].mean())
    f_0_10 = int(b0_10["Class"].sum())
    v_0_10 = float(b0_10.loc[b0_10["Class"] == 1, "Amount"].sum())
    n_0_10 = len(b0_10)

    # Rec 4: Quietest 8 elapsed hours (11,987 tx, 99 fraud, 0.826% vs 0.138% in other 40 hours)
    df["hour"] = (df["Time"] // 3600).astype(int)
    hourly = df.groupby("hour").agg(tx=("Class", "size"), fraud=("Class", "sum")).reset_index()
    quiet_hours = hourly.nsmallest(8, "tx")["hour"].tolist()
    quiet = df[df["hour"].isin(quiet_hours)]
    other = df[~df["hour"].isin(quiet_hours)]
    p_quiet = float(quiet["Class"].mean())
    p_other = float(other["Class"].mean())
    f_quiet = int(quiet["Class"].sum())
    v_quiet = float(quiet.loc[quiet["Class"] == 1, "Amount"].sum())
    n_quiet = len(quiet)
    # Gap-closure vs other 40 hours: excess fraud cases above other-40-hr rate
    expected_at_other = n_quiet * p_other
    excess_quiet_cases = f_quiet - expected_at_other

    rec_rows = []
    # Rec 1 scenarios (20% / 40% / 60% of 500+ fraud value stopped)
    for scen, stop_share in [("Low", 0.20), ("Base", 0.40), ("High", 0.60)]:
        val_saved = v_500 * stop_share
        cases_saved = int(b500["Class"].sum()) * stop_share
        days_confirm = two_proportion_days(p_500, stop_share, n_500 / window_days)
        rec_rows.append({
            "rec_id": "R1",
            "recommendation": "Risk-ranked queue for 500+ transactions",
            "scope": "Amount > 500 (9,109 tx; 34 fraud; 30,682.65 value)",
            "scenario": scen,
            "assumption_pct": int(stop_share * 100),
            "baseline_fraud_value_2day": round(v_500, 2),
            "projected_fraud_value_protected_2day_est": round(val_saved, 2),
            "pct_of_total_fraud_value_est": round(100 * val_saved / total_fraud_value, 1),
            "projected_fraud_cases_stopped_2day_est": round(cases_saved, 1),
            "days_to_first_signal_est": max(3, math.ceil(days_confirm / 2)),
            "days_to_confirm_est": days_confirm,
        })

    # Rec 2 scenarios (20% / 40% / 60% of 100-500 fraud value stopped via step-up auth)
    for scen, stop_share in [("Low", 0.20), ("Base", 0.40), ("High", 0.60)]:
        val_saved = v_100_500 * stop_share
        cases_saved = int(b100_500["Class"].sum()) * stop_share
        days_confirm = two_proportion_days(p_100_500, stop_share, n_100_500 / window_days)
        rec_rows.append({
            "rec_id": "R2",
            "recommendation": "Step-up authentication for 100 to 500 band (incremental to R1)",
            "scope": "100 < Amount <= 500 (47,290 tx; 91 fraud; 21,052.28 value)",
            "scenario": scen,
            "assumption_pct": int(stop_share * 100),
            "baseline_fraud_value_2day": round(v_100_500, 2),
            "projected_fraud_value_protected_2day_est": round(val_saved, 2),
            "pct_of_total_fraud_value_est": round(100 * val_saved / total_fraud_value, 1),
            "projected_fraud_cases_stopped_2day_est": round(cases_saved, 1),
            "days_to_first_signal_est": max(3, math.ceil(days_confirm / 2)),
            "days_to_confirm_est": days_confirm,
        })

    # Rec 3 scenarios (20% / 40% / 60% of 0 to 10 band cases stopped via automated velocity rules)
    for scen, stop_share in [("Low", 0.20), ("Base", 0.40), ("High", 0.60)]:
        val_saved = v_0_10 * stop_share
        cases_saved = f_0_10 * stop_share
        days_confirm = two_proportion_days(p_0_10, stop_share, n_0_10 / window_days)
        rec_rows.append({
            "rec_id": "R3",
            "recommendation": "Automated velocity rules for 0 to 10 band (card-testing pattern)",
            "scope": "Amount <= 10 (99,821 tx; 238 fraud; 449.31 value)",
            "scenario": scen,
            "assumption_pct": int(stop_share * 100),
            "baseline_fraud_value_2day": round(v_0_10, 2),
            "projected_fraud_value_protected_2day_est": round(val_saved, 2),
            "pct_of_total_fraud_value_est": round(100 * val_saved / total_fraud_value, 1),
            "projected_fraud_cases_stopped_2day_est": round(cases_saved, 1),
            "days_to_first_signal_est": max(3, math.ceil(days_confirm / 2)),
            "days_to_confirm_est": days_confirm,
        })

    # Rec 4 scenarios (25% / 50% / 75% gap closure on quietest 8 hours toward other-40-hr rate)
    for scen, gap_share in [("Low", 0.25), ("Base", 0.50), ("High", 0.75)]:
        cases_saved = excess_quiet_cases * gap_share
        avg_quiet_val = v_quiet / f_quiet
        val_saved = cases_saved * avg_quiet_val
        eff_stop_share = cases_saved / f_quiet
        days_confirm = two_proportion_days(p_quiet, eff_stop_share, n_quiet / window_days)
        rec_rows.append({
            "rec_id": "R4",
            "recommendation": "Tighter step-up checks in low-traffic windows (after timestamp capture)",
            "scope": "Quietest 8 elapsed hours (11,987 tx; 99 fraud; 0.826% vs 0.138%)",
            "scenario": scen,
            "assumption_pct": int(gap_share * 100),
            "baseline_fraud_value_2day": round(v_quiet, 2),
            "projected_fraud_value_protected_2day_est": round(val_saved, 2),
            "pct_of_total_fraud_value_est": round(100 * val_saved / total_fraud_value, 1),
            "projected_fraud_cases_stopped_2day_est": round(cases_saved, 1),
            "days_to_first_signal_est": max(3, math.ceil(days_confirm / 2)),
            "days_to_confirm_est": days_confirm,
        })

    rec_df = pd.DataFrame(rec_rows)
    rec_df.to_csv(os.path.join(DATA_DIR, "recommendations_impact_summary.csv"), index=False)

    # 3. WBR baseline metrics and RAG thresholds
    wbr_rows = [
        {"metric_type": "Output", "metric_name": "Fraud Rate %", "baseline_value": round(100 * total_fraud / total_tx, 3),
         "unit": "%", "green_threshold": "<= 0.17%", "amber_threshold": "0.18% - 0.25%", "red_threshold": "> 0.25%",
         "owner": "Head of Risk"},
        {"metric_type": "Output", "metric_name": "Fraud Value Rate %", "baseline_value": round(100 * total_fraud_value / float(df["Amount"].sum()), 3),
         "unit": "%", "green_threshold": "<= 0.23%", "amber_threshold": "0.24% - 0.35%", "red_threshold": "> 0.35%",
         "owner": "Head of Risk"},
        {"metric_type": "Output", "metric_name": "500+ Band Fraud Share %", "baseline_value": round(100 * v_500 / total_fraud_value, 1),
         "unit": "%", "green_threshold": "<= 45.0%", "amber_threshold": "45.1% - 55.0%", "red_threshold": "> 55.0%",
         "owner": "Fraud Operations Manager"},
        {"metric_type": "Input", "metric_name": "500+ Risk-Ranked Queue SLA Compliance %", "baseline_value": 0.0,
         "unit": "%", "green_threshold": ">= 95.0%", "amber_threshold": "85.0% - 94.9%", "red_threshold": "< 85.0%",
         "owner": "Fraud Operations Manager"},
        {"metric_type": "Input", "metric_name": "Step-Up Challenge Completion Rate (>100)", "baseline_value": 0.0,
         "unit": "%", "green_threshold": ">= 90.0%", "amber_threshold": "80.0% - 89.9%", "red_threshold": "< 80.0%",
         "owner": "Card Product Manager"},
        {"metric_type": "Input", "metric_name": "Reviews per Fraud Found (500+ Queue)", "baseline_value": round(n_500 / int(b500["Class"].sum()), 1),
         "unit": "ratio", "green_threshold": "<= 150", "amber_threshold": "151 - 240", "red_threshold": "> 240",
         "owner": "Fraud Operations Manager"},
        {"metric_type": "Input", "metric_name": "Exact-1.00 Velocity Rule Block Coverage %", "baseline_value": 0.0,
         "unit": "%", "green_threshold": ">= 90.0%", "amber_threshold": "75.0% - 89.9%", "red_threshold": "< 75.0%",
         "owner": "Risk Analytics Team"},
        {"metric_type": "Input", "metric_name": "Mandatory Metadata Completeness % (Timestamp/Merchant/ID)", "baseline_value": 0.0,
         "unit": "%", "green_threshold": ">= 99.0%", "amber_threshold": "95.0% - 98.9%", "red_threshold": "< 95.0%",
         "owner": "Data / IT Team"},
    ]
    pd.DataFrame(wbr_rows).to_csv(os.path.join(DATA_DIR, "wbr_metrics_baseline.csv"), index=False)

    print("Threshold scenarios:")
    print(thr_out.to_string(index=False))
    print("\nRecommendation impact scenarios:")
    print(rec_df[["rec_id", "scenario", "assumption_pct", "projected_fraud_value_protected_2day_est",
                  "pct_of_total_fraud_value_est", "projected_fraud_cases_stopped_2day_est",
                  "days_to_first_signal_est", "days_to_confirm_est"]].to_string(index=False))


if __name__ == "__main__":
    main()
