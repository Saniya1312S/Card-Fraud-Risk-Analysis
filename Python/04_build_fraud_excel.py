"""
04_build_fraud_excel.py
-----------------------
Builds Excel/Fraud_Risk_Workbook.xlsx from aggregated tables in Data/
with live formulas, charts, data validation, named ranges, the
Review-Cost vs Fraud-Loss Threshold Calculator, Pilot Duration Calculator,
and a formula-driven Checks sheet.

Run from the repo root:
    python Python/04_build_fraud_excel.py
"""
import os

import openpyxl
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

DATA_DIR = "Data"
OUT_PATH = os.path.join("Excel", "Fraud_Risk_Workbook.xlsx")
os.makedirs("Excel", exist_ok=True)

import pandas as pd

# Shared styles
FONT_NAME = "Calibri"
F_TITLE = Font(name=FONT_NAME, size=14, bold=True, color="FFFFFF")
F_SUB = Font(name=FONT_NAME, size=10, italic=True, color="333333")
F_SEC = Font(name=FONT_NAME, size=11, bold=True, color="1F4E78")
F_HDR = Font(name=FONT_NAME, size=10, bold=True, color="FFFFFF")
F_BODY = Font(name=FONT_NAME, size=10, color="000000")
F_BOLD = Font(name=FONT_NAME, size=10, bold=True, color="000000")
F_INPUT = Font(name=FONT_NAME, size=10, bold=True, color="0000FF")
F_PASS = Font(name=FONT_NAME, size=10, bold=True, color="006100")
F_FAIL = Font(name=FONT_NAME, size=10, bold=True, color="9C0006")
F_KPI_VAL = Font(name=FONT_NAME, size=16, bold=True, color="1F4E78")
F_KPI_LBL = Font(name=FONT_NAME, size=9, bold=True, color="595959")

FILL_NAVY = PatternFill("solid", fgColor="1F4E78")
FILL_SLATE = PatternFill("solid", fgColor="2F5597")
FILL_HDR = PatternFill("solid", fgColor="2F5597")
FILL_INPUT = PatternFill("solid", fgColor="DCE6F1")
FILL_PASS = PatternFill("solid", fgColor="C6EFCE")
FILL_ZEBRA = PatternFill("solid", fgColor="F5F7FA")
FILL_KPI = PatternFill("solid", fgColor="EDF2F8")
FILL_BEST = PatternFill("solid", fgColor="E2EFDA")

THIN = Side(border_style="thin", color="D9D9D9")
BORDER_BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BORDER_KPI = Border(
    left=Side(border_style="medium", color="2F5597"),
    right=Side(border_style="medium", color="2F5597"),
    top=Side(border_style="medium", color="2F5597"),
    bottom=Side(border_style="medium", color="2F5597"),
)


def style_banner(ws, max_col, title, subtitle):
    ws.cell(1, 1, title)
    for c in range(1, max_col + 1):
        cell = ws.cell(1, c)
        cell.fill = FILL_NAVY
        cell.font = F_TITLE
        cell.alignment = Alignment(vertical="center", indent=1 if c == 1 else 0)
    ws.row_dimensions[1].height = 28
    ws.cell(2, 1, subtitle).font = F_SUB
    ws.row_dimensions[2].height = 18


def write_df_sheet(wb, name, df, num_formats=None):
    ws = wb.create_sheet(name)
    ws.views.sheetView[0].showGridLines = True
    for c_idx, col in enumerate(df.columns, 1):
        cell = ws.cell(1, c_idx, col)
        cell.font = F_HDR
        cell.fill = FILL_HDR
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 24
    for r_idx, row in enumerate(df.itertuples(index=False), 2):
        for c_idx, val in enumerate(row, 1):
            cell = ws.cell(r_idx, c_idx, val)
            cell.font = F_BODY
            cell.border = BORDER_BOX
            if num_formats and df.columns[c_idx - 1] in num_formats:
                cell.number_format = num_formats[df.columns[c_idx - 1]]
    ws.freeze_panes = "A2"
    return ws


def autofit(ws, min_w=10, max_w=46):
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        best = min_w
        for cell in col:
            if cell.row == 1 and ws.title in ("Executive_Dashboard", "README_Guide", "Impact_Calculator", "Analysis", "Insights", "Checks", "Data_Notes"):
                continue
            val = str(cell.value or "")
            if val.startswith("="):
                best = max(best, 14)
            else:
                lines = val.splitlines() or [""]
                best = max(best, max(len(l) for l in lines) + 3)
        ws.column_dimensions[col_letter].width = min(max_w, best)


def add_named_range(wb, name, sheet_name, cell_ref):
    dn = DefinedName(name, attr_text=f"'{sheet_name}'!${cell_ref[0]}${cell_ref[1:]}")
    wb.defined_names.add(dn)


def main():
    # Load aggregated CSVs produced by Python/SQL pipeline
    kpi_df = pd.read_csv(os.path.join(DATA_DIR, "fraud_kpi_summary.csv"))
    band_df = pd.read_csv(os.path.join(DATA_DIR, "fraud_by_amount_band.csv"))
    period_df = pd.read_csv(os.path.join(DATA_DIR, "fraud_by_time_period.csv"))
    thr_df = pd.read_csv(os.path.join(DATA_DIR, "threshold_decision_scenarios.csv"))
    exact_df = pd.read_csv(os.path.join(DATA_DIR, "sql_results", "Q9_exact_amount_pattern.csv"))
    quiet_df = pd.read_csv(os.path.join(DATA_DIR, "stat_results", "stat_quiet_hours.csv"))
    txtype_df = pd.read_csv(os.path.join(DATA_DIR, "fraud_by_transaction_type.csv"))

    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    # Create presentation sheets first so tab order matches BA standard
    ws_guide = wb.create_sheet("README_Guide")
    ws_dash = wb.create_sheet("Executive_Dashboard")
    ws_anal = wb.create_sheet("Analysis")
    ws_imp = wb.create_sheet("Impact_Calculator")
    ws_ins = wb.create_sheet("Insights")
    ws_wbr = wb.create_sheet("WBR_View")
    ws_exc = wb.create_sheet("Exceptions")
    ws_pil = wb.create_sheet("Pilot_Scorecard")
    ws_chk = wb.create_sheet("Checks")
    ws_notes = wb.create_sheet("Data_Notes")

    # Create aggregated data sheets
    write_df_sheet(wb, "Data_KPIs", kpi_df, {"Value": "#,##0.00"})
    write_df_sheet(wb, "Data_Amount_Band", band_df, {
        "Total_Transactions": "#,##0", "Fraud_Transactions": "#,##0", "Fraud_Rate": "0.000%",
        "Fraud_Value": "#,##0.00", "Total_Value": "#,##0.00",
        "Fraud_Count_Share": "0.0%", "Fraud_Value_Share": "0.0%"
    })
    write_df_sheet(wb, "Data_Time_Period", period_df, {
        "Total_Transactions": "#,##0", "Fraud_Transactions": "#,##0",
        "Fraud_Rate": "0.000%", "Fraud_Value": "#,##0.00", "Total_Value": "#,##0.00"
    })
    write_df_sheet(wb, "Data_Thresholds", thr_df, {
        "tx_flagged_2day": "#,##0", "tx_flagged_per_day_at_data_vol": "#,##0.0",
        "fraud_cases_caught_2day": "#,##0", "fraud_value_covered_2day": "#,##0.00",
        "fraud_value_per_day_at_data_vol": "#,##0.00", "flagged_per_fraud_found": "#,##0.0"
    })
    write_df_sheet(wb, "Data_Exact_Amounts", exact_df, {
        "transactions": "#,##0", "fraud_cases": "#,##0",
        "pct_of_fraud": "0.0", "pct_of_transactions": "0.00", "fraud_rate_pct": "0.000"
    })
    write_df_sheet(wb, "Data_Quiet_Hours", quiet_df, {
        "tx": "#,##0", "fraud": "#,##0", "rate_pct": "0.000",
        "pct_of_transactions": "0.0", "pct_of_fraud": "0.0"
    })
    write_df_sheet(wb, "Data_Tx_Type", txtype_df, {
        "Transactions": "#,##0", "Average_Amount": "#,##0.00", "Median_Amount": "#,##0.00",
        "Maximum_Amount": "#,##0.00", "Total_Amount": "#,##0.00"
    })

    # ---------------- 1. README_Guide ----------------
    style_banner(ws_guide, 5, "Credit Card Fraud Risk Workbook — User Guide",
                 "Learning project on ULB Kaggle dataset (283,726 cleaned transactions, ~2 elapsed days). Formula-driven from aggregated CSVs.")
    guide_rows = [
        ("Sheet Name", "Purpose", "Key Contents", "Notes"),
        ("README_Guide", "Workbook navigation and colour rules", "Sheet map, how to use what-if inputs, colour legend", "Start here"),
        ("Executive_Dashboard", "Headline KPIs and visual story", "5 live KPI cards + 4 charts", "500+ holds 52.4% of fraud value"),
        ("Analysis", "Formula-driven summary tables", "Amount band, time period, thresholds, exact amounts, quiet hours", "Dynamic formulas (no PivotTables; aggregated tables loaded)"),
        ("Impact_Calculator", "What-if model & signature feature", "Review-Cost vs Fraud-Loss Threshold Calculator + R1-R4 scenario & pilot days", "Edit blue cells only"),
        ("Insights", "Decision-ready findings", "Top 6 findings in Insight / So what / Action / Confidence format", "Confidence grounded in case counts"),
        ("Checks", "Automated reconciliation audit", "14 formula tests verifying totals, shares, and logic", "All checks must read PASS"),
        ("Data_Notes", "Data lineage & caveats", "Source, duplicate removal, elapsed-time limit, aggregated-table note", "283k raw rows not embedded"),
        ("Data_* sheets", "Aggregated CSV tables from Python/SQL", "Data_KPIs, Data_Amount_Band, Data_Time_Period, Data_Thresholds, etc.", "Read-only source tables"),
    ]
    ws_guide.cell(4, 1, "1. Sheet Map").font = F_SEC
    for r_i, row in enumerate(guide_rows, 5):
        for c_i, val in enumerate(row, 1):
            cell = ws_guide.cell(r_i, c_i, val)
            cell.border = BORDER_BOX
            if r_i == 5:
                cell.font = F_HDR
                cell.fill = FILL_HDR
            else:
                cell.font = F_BOLD if c_i == 1 else F_BODY
                if r_i % 2 == 1:
                    cell.fill = FILL_ZEBRA
    ws_guide.cell(15, 1, "2. Colour Legend & Rules").font = F_SEC
    legend = [
        ("Style", "Meaning", "Rule"),
        ("Blue text on light-blue fill", "Editable input / assumption", "Replace with bank's real volume, review cost, or recovery rate"),
        ("Black text", "Formula output", "Do not overwrite; recalculates automatically"),
        ("Green PASS / Red FAIL", "Automated reconciliation test", "Checks sheet must show 100% PASS"),
    ]
    for r_i, row in enumerate(legend, 16):
        for c_i, val in enumerate(row, 1):
            cell = ws_guide.cell(r_i, c_i, val)
            cell.border = BORDER_BOX
            if r_i == 16:
                cell.font = F_HDR
                cell.fill = FILL_HDR
            else:
                cell.font = F_INPUT if (r_i == 17 and c_i == 1) else F_BODY
                if r_i == 17 and c_i == 1:
                    cell.fill = FILL_INPUT
                elif r_i == 19 and c_i == 1:
                    cell.font = F_PASS
                    cell.fill = FILL_PASS
    ws_guide.freeze_panes = "A5"

    # ---------------- 3. Analysis (build before Dashboard so Dashboard can reference clean tables) ----------------
    style_banner(ws_anal, 9, "Analysis — Formula-Driven Summary Tables",
                 "All metrics computed via formulas referencing Data_* sheets. Note: dynamic formula tables are used instead of PivotTables.")

    # Table A: Amount Band (rows 5-11)
    ws_anal.cell(4, 1, "A. Fraud Concentration by Amount Band").font = F_SEC
    headers_a = ["Amount Band", "Transactions", "Share of Tx", "Fraud Cases", "Share of Fraud Cases",
                 "Fraud Rate %", "Fraud Value", "Share of Fraud Value", "Total Value"]
    for c_i, h in enumerate(headers_a, 1):
        cell = ws_anal.cell(5, c_i, h)
        cell.font = F_HDR
        cell.fill = FILL_HDR
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
    for idx in range(5):
        r = 6 + idx
        sr = 2 + idx
        ws_anal.cell(r, 1, f"=Data_Amount_Band!A{sr}")
        ws_anal.cell(r, 2, f"=SUMIFS(Data_Amount_Band!B$2:B$6,Data_Amount_Band!A$2:A$6,A{r})").number_format = "#,##0"
        ws_anal.cell(r, 3, f"=B{r}/B$11").number_format = "0.0%"
        ws_anal.cell(r, 4, f"=SUMIFS(Data_Amount_Band!C$2:C$6,Data_Amount_Band!A$2:A$6,A{r})").number_format = "#,##0"
        ws_anal.cell(r, 5, f"=D{r}/D$11").number_format = "0.0%"
        ws_anal.cell(r, 6, f"=D{r}/B{r}").number_format = "0.000%"
        ws_anal.cell(r, 7, f"=SUMIFS(Data_Amount_Band!E$2:E$6,Data_Amount_Band!A$2:A$6,A{r})").number_format = "#,##0.00"
        ws_anal.cell(r, 8, f"=G{r}/G$11").number_format = "0.0%"
        ws_anal.cell(r, 9, f"=SUMIFS(Data_Amount_Band!F$2:F$6,Data_Amount_Band!A$2:A$6,A{r})").number_format = "#,##0.00"
        for c_i in range(1, 10):
            ws_anal.cell(r, c_i).font = F_BODY
            ws_anal.cell(r, c_i).border = BORDER_BOX
    # Total row 11
    ws_anal.cell(11, 1, "Total")
    ws_anal.cell(11, 2, "=SUM(B6:B10)").number_format = "#,##0"
    ws_anal.cell(11, 3, "=SUM(C6:C10)").number_format = "0.0%"
    ws_anal.cell(11, 4, "=SUM(D6:D10)").number_format = "#,##0"
    ws_anal.cell(11, 5, "=SUM(E6:E10)").number_format = "0.0%"
    ws_anal.cell(11, 6, "=D11/B11").number_format = "0.000%"
    ws_anal.cell(11, 7, "=SUM(G6:G10)").number_format = "#,##0.00"
    ws_anal.cell(11, 8, "=SUM(H6:H10)").number_format = "0.0%"
    ws_anal.cell(11, 9, "=SUM(I6:I10)").number_format = "#,##0.00"
    for c_i in range(1, 10):
        ws_anal.cell(11, c_i).font = F_BOLD
        ws_anal.cell(11, c_i).border = BORDER_BOX
        ws_anal.cell(11, c_i).fill = FILL_KPI

    # Table B: Elapsed Time Period (rows 14-23)
    ws_anal.cell(13, 1, "B. Fraud Rate by Elapsed 6-Hour Period (not clock time)").font = F_SEC
    headers_b = ["Elapsed Period", "Transactions", "Fraud Cases", "Fraud Rate %", "Fraud Value", "Share of Fraud Cases"]
    for c_i, h in enumerate(headers_b, 1):
        cell = ws_anal.cell(14, c_i, h)
        cell.font = F_HDR
        cell.fill = FILL_HDR
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
    for idx in range(8):
        r = 15 + idx
        sr = 2 + idx
        ws_anal.cell(r, 1, f"=Data_Time_Period!A{sr}")
        ws_anal.cell(r, 2, f"=SUMIFS(Data_Time_Period!B$2:B$9,Data_Time_Period!A$2:A$9,A{r})").number_format = "#,##0"
        ws_anal.cell(r, 3, f"=SUMIFS(Data_Time_Period!C$2:C$9,Data_Time_Period!A$2:A$9,A{r})").number_format = "#,##0"
        ws_anal.cell(r, 4, f"=C{r}/B{r}").number_format = "0.000%"
        ws_anal.cell(r, 5, f"=SUMIFS(Data_Time_Period!E$2:E$9,Data_Time_Period!A$2:A$9,A{r})").number_format = "#,##0.00"
        ws_anal.cell(r, 6, f"=C{r}/C$23").number_format = "0.0%"
        for c_i in range(1, 7):
            ws_anal.cell(r, c_i).font = F_BODY
            ws_anal.cell(r, c_i).border = BORDER_BOX
    ws_anal.cell(23, 1, "Total")
    ws_anal.cell(23, 2, "=SUM(B15:B22)").number_format = "#,##0"
    ws_anal.cell(23, 3, "=SUM(C15:C22)").number_format = "#,##0"
    ws_anal.cell(23, 4, "=C23/B23").number_format = "0.000%"
    ws_anal.cell(23, 5, "=SUM(E15:E22)").number_format = "#,##0.00"
    ws_anal.cell(23, 6, "=SUM(F15:F22)").number_format = "0.0%"
    for c_i in range(1, 7):
        ws_anal.cell(23, c_i).font = F_BOLD
        ws_anal.cell(23, c_i).border = BORDER_BOX
        ws_anal.cell(23, c_i).fill = FILL_KPI

    # Table C: Threshold Workload Table (rows 26-31)
    ws_anal.cell(25, 1, "C. Threshold Workload vs Fraud Value Covered (SQL Q6)").font = F_SEC
    headers_c = ["Rule", "Tx Flagged (2-day)", "% of All Tx", "Fraud Cases Caught", "% of Fraud Value", "Flagged per Fraud Found"]
    for c_i, h in enumerate(headers_c, 1):
        cell = ws_anal.cell(26, c_i, h)
        cell.font = F_HDR
        cell.fill = FILL_HDR
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
    for idx in range(5):
        r = 27 + idx
        sr = 2 + idx
        ws_anal.cell(r, 1, f"=Data_Thresholds!B{sr}")
        ws_anal.cell(r, 2, f"=INDEX(Data_Thresholds!C$2:C$6,MATCH(A{r},Data_Thresholds!B$2:B$6,0))").number_format = "#,##0"
        ws_anal.cell(r, 3, f"=B{r}/B$11").number_format = "0.00%"
        ws_anal.cell(r, 4, f"=INDEX(Data_Thresholds!F$2:F$6,MATCH(A{r},Data_Thresholds!B$2:B$6,0))").number_format = "#,##0"
        ws_anal.cell(r, 5, f"=INDEX(Data_Thresholds!H$2:H$6,MATCH(A{r},Data_Thresholds!B$2:B$6,0))/G$11").number_format = "0.0%"
        ws_anal.cell(r, 6, f"=B{r}/D{r}").number_format = "#,##0.0"
        for c_i in range(1, 7):
            ws_anal.cell(r, c_i).font = F_BODY
            ws_anal.cell(r, c_i).border = BORDER_BOX

    # Table D: Exact Amount & Quiet Hours (rows 34-41)
    ws_anal.cell(33, 1, "D. Exact-Amount Card-Testing Pattern & Quiet-Hours Split").font = F_SEC
    headers_d = ["Segment", "Transactions", "Fraud Cases", "% of All Fraud", "% of All Tx", "Fraud Rate %"]
    for c_i, h in enumerate(headers_d, 1):
        cell = ws_anal.cell(34, c_i, h)
        cell.font = F_HDR
        cell.fill = FILL_HDR
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
    for idx in range(4):
        r = 35 + idx
        sr = 2 + idx
        ws_anal.cell(r, 1, f"=Data_Exact_Amounts!A{sr}")
        ws_anal.cell(r, 2, f"=Data_Exact_Amounts!B{sr}").number_format = "#,##0"
        ws_anal.cell(r, 3, f"=Data_Exact_Amounts!C{sr}").number_format = "#,##0"
        ws_anal.cell(r, 4, f"=C{r}/D$11").number_format = "0.0%"
        ws_anal.cell(r, 5, f"=B{r}/B$11").number_format = "0.00%"
        ws_anal.cell(r, 6, f"=C{r}/B{r}").number_format = "0.000%"
        for c_i in range(1, 7):
            ws_anal.cell(r, c_i).font = F_BODY
            ws_anal.cell(r, c_i).border = BORDER_BOX
    for idx in range(2):
        r = 39 + idx
        sr = 2 + idx
        ws_anal.cell(r, 1, f"=Data_Quiet_Hours!A{sr}")
        ws_anal.cell(r, 2, f"=Data_Quiet_Hours!B{sr}").number_format = "#,##0"
        ws_anal.cell(r, 3, f"=Data_Quiet_Hours!C{sr}").number_format = "#,##0"
        ws_anal.cell(r, 4, f"=C{r}/D$11").number_format = "0.0%"
        ws_anal.cell(r, 5, f"=B{r}/B$11").number_format = "0.0%"
        ws_anal.cell(r, 6, f"=C{r}/B{r}").number_format = "0.000%"
        for c_i in range(1, 7):
            ws_anal.cell(r, c_i).font = F_BODY
            ws_anal.cell(r, c_i).border = BORDER_BOX
    ws_anal.freeze_panes = "A6"

    # ---------------- 4. Impact_Calculator ----------------
    style_banner(ws_imp, 9, "Impact_Calculator — Threshold Cost-Benefit & Recommendation Scenarios",
                 "Blue cells are editable assumptions (replace with the bank's real figures). Black cells recalculate automatically.")

    # Section 1: Editable Assumptions & Scenario Selector
    ws_imp.cell(4, 1, "1. Editable Assumptions & Scenario Selector").font = F_SEC
    assumptions = [
        ("Selected Impact Scenario", "Base", "@", "Select Low / Base / High from dropdown", "Scenario_Choice"),
        ("Daily Transaction Volume (tx/day)", 141863, "#,##0", "Assumption: dataset volume (283,726) divided by its 2-day span; replace with real daily volume", "Assumed_Daily_Tx_Vol"),
        ("Cost per Manual Review (amount units/review)", 5.00, "#,##0.00", "Assumption, replace with real analyst cost per alert", "Assumed_Review_Cost"),
        ("Post-Catch Recoverable Share (%)", 0.40, "0%", "Share of flagged fraud recovered after alert (separate from 20%/40%/60% catch-rate scenarios)", "Assumed_Post_Catch_Recovery"),
    ]
    for idx, (lbl, val, num_fmt, note, nr_name) in enumerate(assumptions):
        r = 5 + idx
        ws_imp.cell(r, 1, lbl).font = F_BOLD
        c_val = ws_imp.cell(r, 2, val)
        c_val.font = F_INPUT
        c_val.fill = FILL_INPUT
        c_val.number_format = num_fmt
        c_val.border = BORDER_BOX
        ws_imp.cell(r, 3, note).font = F_SUB
        add_named_range(wb, nr_name, "Impact_Calculator", f"B{r}")

    dv = DataValidation(type="list", formula1='"Low,Base,High"', allow_blank=False)
    ws_imp.add_data_validation(dv)
    dv.add(ws_imp["B5"])

    # Section 2: Signature Feature — Review-Cost vs Fraud-Loss Threshold Calculator
    ws_imp.cell(10, 1, "2. Review-Cost vs Fraud-Loss Threshold Calculator (Signature Decision Tool)").font = F_SEC
    thr_hdrs = [
        "Threshold Rule", "Share of All Tx Flagged", "Est. Reviews / Day",
        "Share of Fraud Value Covered", "Gross Fraud Value Covered / Day",
        "Est. Fraud Value Recovered / Day", "Est. Manual Review Cost / Day",
        "Est. Net Benefit / Day", "Best Threshold?"
    ]
    for c_i, h in enumerate(thr_hdrs, 1):
        cell = ws_imp.cell(11, c_i, h)
        cell.font = F_HDR
        cell.fill = FILL_HDR
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
    ws_imp.row_dimensions[11].height = 28

    for idx in range(5):
        r = 12 + idx
        ar = 27 + idx
        ws_imp.cell(r, 1, f"=Analysis!A{ar}")
        ws_imp.cell(r, 2, f"=Analysis!C{ar}").number_format = "0.00%"
        ws_imp.cell(r, 3, f"=Assumed_Daily_Tx_Vol*B{r}").number_format = "#,##0"
        ws_imp.cell(r, 4, f"=Analysis!E{ar}").number_format = "0.0%"
        # Daily fraud value at assumed volume scales proportionally to dataset fraud value rate (Analysis!G11/Analysis!I11 * avg tx amt * daily vol)
        ws_imp.cell(r, 5, f"=D{r}*(Analysis!G$11/Analysis!B$11)*Assumed_Daily_Tx_Vol").number_format = "#,##0.00"
        ws_imp.cell(r, 6, f"=E{r}*Assumed_Post_Catch_Recovery").number_format = "#,##0.00"
        ws_imp.cell(r, 7, f"=C{r}*Assumed_Review_Cost").number_format = "#,##0.00"
        ws_imp.cell(r, 8, f"=F{r}-G{r}").number_format = "#,##0.00"
        ws_imp.cell(r, 9, f'=IF(H{r}=MAX($H$12:$H$16),"BEST NET BENEFIT","")').alignment = Alignment(horizontal="center")
        for c_i in range(1, 10):
            ws_imp.cell(r, c_i).font = F_BOLD if c_i in (1, 8, 9) else F_BODY
            ws_imp.cell(r, c_i).border = BORDER_BOX
            if idx == 4:
                ws_imp.cell(r, c_i).fill = FILL_BEST

    # Section 3: Recommendation What-If & Pilot Duration Calculator
    ws_imp.cell(18, 1, "3. Recommendation Impact & Pilot Duration Calculator (linked to Selected Scenario)").font = F_SEC
    rec_hdrs = [
        "Rec ID", "Recommendation Scope", "Low %", "Base %", "High %",
        "Active % (Scenario)", "Baseline Fraud Value (2-day)", "Est. Value Protected (2-day)",
        "Days to Confirm (min 7d)"
    ]
    for c_i, h in enumerate(rec_hdrs, 1):
        cell = ws_imp.cell(19, c_i, h)
        cell.font = F_HDR
        cell.fill = FILL_HDR
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
    ws_imp.row_dimensions[19].height = 28

    rec_defs = [
        ("R1", "500+ Risk-Ranked Queue (Amount > 500)", 0.20, 0.40, 0.60, "=Analysis!G10", "=Analysis!B10", "=Analysis!D10/Analysis!B10"),
        ("R2", "Step-Up Auth 100-500 (Incremental to R1)", 0.20, 0.40, 0.60, "=Analysis!G9", "=Analysis!B9", "=Analysis!D9/Analysis!B9"),
        ("R3", "Velocity Rules 0-10 Band (Card-Testing)", 0.20, 0.40, 0.60, "=Analysis!G6", "=Analysis!B6", "=Analysis!D6/Analysis!B6"),
        ("R4", "Low-Traffic Window Checks (Quietest 8 hrs)", 0.25, 0.50, 0.75, "=Analysis!E39", "=Analysis!B39", "=Analysis!C39/Analysis!B39"),
    ]
    for idx, (rid, desc, lo, ba, hi, base_val_f, band_n_f, p1_f) in enumerate(rec_defs):
        r = 20 + idx
        ws_imp.cell(r, 1, rid).font = F_BOLD
        ws_imp.cell(r, 2, desc).font = F_BODY
        for c_off, pct_v in enumerate((lo, ba, hi)):
            c = ws_imp.cell(r, 3 + c_off, pct_v)
            c.font = F_INPUT
            c.fill = FILL_INPUT
            c.number_format = "0%"
        ws_imp.cell(r, 6, f'=IF(Scenario_Choice="Low",C{r},IF(Scenario_Choice="Base",D{r},E{r}))').number_format = "0%"
        ws_imp.cell(r, 7, base_val_f).number_format = "#,##0.00"
        if rid == "R4":
            # Gap closure against other-40-hr fraud rate (0.138%)
            ws_imp.cell(r, 8, f"=((Analysis!C39-(Analysis!B39*(Analysis!C40/Analysis!B40)))/Analysis!C39)*G{r}*F{r}").number_format = "#,##0.00"
            eff_stop = f"(((Analysis!C39-(Analysis!B39*(Analysis!C40/Analysis!B40)))/Analysis!C39)*F{r})"
        else:
            ws_imp.cell(r, 8, f"=G{r}*F{r}").number_format = "#,##0.00"
            eff_stop = f"F{r}"
        # Pilot duration formula: MAX(7, ROUNDUP(2 * 7.84 * (p1*(1-p1) + p2*(1-p2)) / ((p1-p2)^2) / (daily_vol * band_share), 0))
        band_share = f"({band_n_f.lstrip('=')}/Analysis!$B$11)"
        p1 = p1_f.lstrip("=")
        p2 = f"(({p1})*(1-{eff_stop}))"
        n2_arms = f"(2*7.84*(({p1})*(1-({p1}))+{p2}*(1-{p2}))/((({p1})-{p2})^2))"
        ws_imp.cell(r, 9, f"=MAX(7,ROUNDUP({n2_arms}/(Assumed_Daily_Tx_Vol*{band_share}),0))").number_format = "#,##0"
        for c_i in range(1, 10):
            ws_imp.cell(r, c_i).border = BORDER_BOX
            if c_i in (1, 6, 7, 8, 9):
                ws_imp.cell(r, c_i).font = F_BOLD if c_i in (1, 8, 9) else F_BODY

    # Total row for R1-R3 (non-overlapping amount bands; 50 to 100 band excluded)
    ws_imp.cell(24, 1, "R1-R3")
    ws_imp.cell(24, 2, "Combined Non-Overlapping Tiers (R1 >500 + R2 100-500 + R3 0-10; 50-100 excluded)")
    ws_imp.cell(24, 7, "=SUM(G20:G22)").number_format = "#,##0.00"
    ws_imp.cell(24, 8, "=SUM(H20:H22)").number_format = "#,##0.00"
    ws_imp.cell(24, 9, "=MAX(I20:I22)").number_format = "#,##0"
    for c_i in range(1, 10):
        ws_imp.cell(24, c_i).font = F_BOLD
        ws_imp.cell(24, c_i).fill = FILL_KPI
        ws_imp.cell(24, c_i).border = BORDER_BOX

    ws_imp.cell(26, 1, "Pilot note: 50/50 holdout, minimum 7-day cycle to cover weekday/weekend traffic. Day counts are planning estimates based on an assumed 141,863 transactions per day (dataset volume divided by its 2-day span); replace with the real daily volume.").font = F_SUB
    ws_imp.freeze_panes = "A4"

    # ---------------- 2. Executive_Dashboard ----------------
    style_banner(ws_dash, 10, "Fraud Radar: Pilot-Ready Risk Monitoring and Review-Cost Optimisation",
                 "Decision this supports: Where a fraud team should set its review line, and how to prove it works in a pilot. (283,726 cleaned tx; 473 fraud).")

    kpis = [
        ("TOTAL TRANSACTIONS", "=Analysis!B11", "#,##0"),
        ("FRAUD TRANSACTIONS", "=Analysis!D11", "#,##0"),
        ("FRAUD RATE %", "=Analysis!F11", "0.000%"),
        ("FRAUD VALUE", "=Analysis!G11", "#,##0.00"),
        ("FRAUD VALUE RATE %", "=Analysis!G11/Analysis!I11", "0.000%"),
    ]
    for i, (lbl, form, fmt) in enumerate(kpis):
        col = 1 + i * 2
        c_lbl = ws_dash.cell(4, col, lbl)
        c_lbl.font = F_KPI_LBL
        c_lbl.fill = FILL_KPI
        c_lbl.alignment = Alignment(horizontal="center")
        c_val = ws_dash.cell(5, col, form)
        c_val.font = F_KPI_VAL
        c_val.fill = FILL_KPI
        c_val.number_format = fmt
        c_val.alignment = Alignment(horizontal="center")
        c_lbl.border = BORDER_KPI
        c_val.border = BORDER_KPI
    ws_dash.row_dimensions[4].height = 20
    ws_dash.row_dimensions[5].height = 30

    # Chart 1: Fraud Cases Share vs Fraud Value Share by Amount Band
    c1 = BarChart()
    c1.type = "col"
    c1.grouping = "clustered"
    c1.title = "Fraud Cases Share vs Value Share by Band"
    c1.y_axis.number_format = "0%"
    data1 = Reference(ws_anal, min_col=5, max_col=5, min_row=5, max_row=10)
    data1b = Reference(ws_anal, min_col=8, max_col=8, min_row=5, max_row=10)
    cats1 = Reference(ws_anal, min_col=1, min_row=6, max_row=10)
    c1.add_data(data1, titles_from_data=True)
    c1.add_data(data1b, titles_from_data=True)
    c1.set_categories(cats1)
    c1.width = 14
    c1.height = 8
    ws_dash.add_chart(c1, "A7")

    # Chart 2: Fraud Rate % by Amount Band
    c2 = BarChart()
    c2.type = "col"
    c2.title = "Fraud Rate (%) by Amount Band"
    c2.y_axis.number_format = "0.00%"
    c2.add_data(Reference(ws_anal, min_col=6, max_col=6, min_row=5, max_row=10), titles_from_data=True)
    c2.set_categories(cats1)
    c2.legend = None
    c2.width = 14
    c2.height = 8
    ws_dash.add_chart(c2, "F7")

    # Chart 3: Fraud Rate % by Elapsed 6-Hour Period
    c3 = LineChart()
    c3.title = "Fraud Rate (%) by Elapsed 6-Hour Period"
    c3.y_axis.number_format = "0.00%"
    c3.add_data(Reference(ws_anal, min_col=4, max_col=4, min_row=14, max_row=22), titles_from_data=True)
    c3.set_categories(Reference(ws_anal, min_col=1, min_row=15, max_row=22))
    c3.legend = None
    c3.width = 14
    c3.height = 8
    ws_dash.add_chart(c3, "A24")

    # Chart 4: Threshold Net Benefit / Day (from Impact_Calculator)
    c4 = BarChart()
    c4.type = "col"
    c4.title = "Threshold Net Benefit / Day (Cost vs Recovery)"
    c4.add_data(Reference(ws_imp, min_col=8, max_col=8, min_row=11, max_row=16), titles_from_data=True)
    c4.set_categories(Reference(ws_imp, min_col=1, min_row=12, max_row=16))
    c4.legend = None
    c4.width = 14
    c4.height = 8
    ws_dash.add_chart(c4, "F24")
    ws_dash.freeze_panes = "A4"

    # ---------------- 5. Insights ----------------
    style_banner(ws_ins, 5, "Insights — Top 6 Decision-Driving Findings",
                 "Written in Insight / So what / Action / Confidence format. Statistical test details live in Documentation/statistical_appendix.md.")
    ins_rows = [
        ("#", "Insight (with business number)", "So what (business consequence)", "Action (Rec ID)", "Confidence"),
        ("1", "500+ holds 52.4% of fraud value (30,682.65) in just 3.2% of transactions (34 frauds in 9,109).",
         "Blanket manual review means 268 checks per fraud found, so a risk-ranked queue is needed.", "R1", "High: 9,109 tx; 500+ vs rest confidence intervals do not overlap"),
        ("2", "Transactions above 100 carry 88.3% of all fraud value (51,734.93 across 125 cases) in 19.9% of traffic.",
         "Blocking everything above 100 would disrupt nearly 1 in 5 genuine customers.", "R2", "High: 125 fraud cases; 88.3% cumulative value share"),
        ("3", "0 to 10 holds 50.3% of fraud cases (238 of 473) but only 0.8% of fraud value (449.31).",
         "Manual review costs more than the loss in this band; automation must handle it.", "R3", "High: 238 fraud cases in 99,821 transactions"),
        ("4", "22.2% of fraud cases are exactly 1.00 (105 frauds), 5.3% are 0.00 (25), and 5.7% are 99.99 (27, 8.18% fraud rate).",
         "Matches card-testing and exact-value abuse patterns that velocity rules can catch without cardholder friction.", "R3", "Medium-High: clear exact-amount cluster; card ID missing to confirm repeats"),
        ("5", "The 8 quietest elapsed hours (4.2% of traffic) hold 20.9% of fraud (99 cases): 0.826% vs 0.138% rate.",
         "Fraud keeps arriving when genuine traffic drops (6x rate), supporting tighter checks in quiet windows once real timestamps exist.", "R4", "High: 99 vs 374 cases picked by volume alone; needs real clock timestamps"),
        ("6", "Accuracy is misleading (99.83% by predicting zero fraud); typical fraud is smaller (median 9.82 vs 22.00).",
         "Teams must track fraud rate, fraud value rate, and concentration instead of overall accuracy.", "R6", "High: 283,726 transactions; verified across Python, SQL, Power BI"),
    ]
    for r_i, row in enumerate(ins_rows, 4):
        for c_i, val in enumerate(row, 1):
            cell = ws_ins.cell(r_i, c_i, val)
            cell.border = BORDER_BOX
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if r_i == 4:
                cell.font = F_HDR
                cell.fill = FILL_HDR
            else:
                cell.font = F_BOLD if c_i in (1, 4) else F_BODY
                if r_i % 2 == 1:
                    cell.fill = FILL_ZEBRA
    ws_ins.freeze_panes = "A5"

    # ---------------- 5b. WBR_View ----------------
    style_banner(ws_wbr, 7, "WBR_View — Weekly Business Review (Input vs Output Metrics)",
                 "Separates controllable operational inputs from lagging fraud outputs. Red / Amber / Green thresholds anchored to baseline.")
    for c_i, h in enumerate(["Type", "Metric Name", "Baseline (Formula)", "Green", "Amber", "Red", "Owner"], 1):
        c = ws_wbr.cell(4, c_i, h); c.font = F_HDR; c.fill = FILL_HDR
    wbr_rows = [
        ("Output", "Fraud Rate %", "=Analysis!F11", "<= 0.17%", "0.18% - 0.25%", "> 0.25%", "Head of Risk", "0.000%"),
        ("Output", "Fraud Value Rate %", "=Analysis!G11/Analysis!I11", "<= 0.23%", "0.24% - 0.35%", "> 0.35%", "Head of Risk", "0.000%"),
        ("Output", "500+ Band Fraud Value Share %", "=Analysis!H10", "<= 45.0%", "45.1% - 55.0%", "> 55.0%", "Fraud Operations Manager", "0.0%"),
        ("Input", "Reviews per Fraud Found (500+ Blanket)", "=Analysis!F31", "<= 150", "151 - 240", "> 240", "Fraud Operations Manager", "#,##0.0"),
        ("Input", "500+ Queue SLA Compliance % (To-Be)", "=0", ">= 95.0%", "85.0% - 94.9%", "< 85.0%", "Fraud Operations Manager", "0.0%"),
        ("Input", "Step-Up Completion Rate >100 (To-Be)", "=0", ">= 90.0%", "80.0% - 89.9%", "< 80.0%", "Card Product Manager", "0.0%"),
        ("Input", "Metadata Completeness % (To-Be)", "=0", ">= 99.0%", "95.0% - 98.9%", "< 95.0%", "Data / IT Team", "0.0%"),
    ]
    for idx, (mt, mn, form, g, a, rd, own, nfmt) in enumerate(wbr_rows):
        r = 5 + idx
        ws_wbr.cell(r, 1, mt).font = F_BOLD; ws_wbr.cell(r, 2, mn).font = F_BODY
        c_v = ws_wbr.cell(r, 3, form); c_v.font = F_BOLD; c_v.number_format = nfmt
        ws_wbr.cell(r, 4, g); ws_wbr.cell(r, 5, a); ws_wbr.cell(r, 6, rd); ws_wbr.cell(r, 7, own)
        for c_i in range(1, 8): ws_wbr.cell(r, c_i).border = BORDER_BOX
    ws_wbr.freeze_panes = "A5"

    # ---------------- 5c. Exceptions ----------------
    style_banner(ws_exc, 6, "Exceptions — Same-Day Operational Alerts",
                 "Flags amount bands or elapsed windows exceeding baseline fraud rate (0.167%) or high-loss thresholds.")
    for c_i, h in enumerate(["Segment", "Transactions", "Fraud Cases", "Fraud Rate %", "Fraud Value", "Owner & Same-Day Action"], 1):
        c = ws_exc.cell(4, c_i, h); c.font = F_HDR; c.fill = FILL_HDR
    exc_rows = [
        ("500+ Band", "=Analysis!B10", "=Analysis!D10", "=Analysis!F10", "=Analysis!G10", "Fraud Ops Mgr: Route to risk-ranked priority queue"),
        ("100 to 500 Band", "=Analysis!B9", "=Analysis!D9", "=Analysis!F9", "=Analysis!G9", "Card Product Mgr: Trigger step-up authentication"),
        ("0 to 10 Band (Card-Testing)", "=Analysis!B6", "=Analysis!D6", "=Analysis!F6", "=Analysis!G6", "Fraud Ops Mgr: Enforce automated velocity rules (no manual queue)"),
        ("Quietest 8 Elapsed Hours", "=Analysis!B39", "=Analysis!C39", "=Analysis!F39", "=Analysis!E39", "Risk Analytics: Capture real clock timestamps, then tighten off-peak step-up"),
    ]
    for idx, (seg, f_tx, f_fr, f_rt, f_val, act) in enumerate(exc_rows):
        r = 5 + idx
        ws_exc.cell(r, 1, seg).font = F_BOLD
        ws_exc.cell(r, 2, f_tx).number_format = "#,##0"
        ws_exc.cell(r, 3, f_fr).number_format = "#,##0"
        ws_exc.cell(r, 4, f_rt).number_format = "0.000%"
        ws_exc.cell(r, 5, f_val).number_format = "#,##0.00"
        ws_exc.cell(r, 6, act)
        for c_i in range(1, 7): ws_exc.cell(r, c_i).border = BORDER_BOX
    ws_exc.freeze_panes = "A5"

    # ---------------- 5d. Pilot_Scorecard ----------------
    style_banner(ws_pil, 8, "Pilot_Scorecard — 50/50 Holdout Pilot Tracking (500+ Queue)",
                 "Pilot columns are intentionally blank ('to be filled during the pilot'). Decision updates automatically once pilot results are entered.")
    for c_i, h in enumerate(["Metric", "Baseline (Data)", "Target (Base 40%)", "Pilot Control (to be filled)", "Pilot Treatment (to be filled)", "Stop Rule", "RAG Status", "Decision"], 1):
        c = ws_pil.cell(4, c_i, h); c.font = F_HDR; c.fill = FILL_HDR; c.alignment = Alignment(wrap_text=True, horizontal="center")
    pil_rows = [
        ("500+ Fraud Rate %", "=Analysis!F10", "=Analysis!F10*0.60", None, None, "Abort if false-decline complaints > 0.5%", '=IF(ISBLANK(E5),"PENDING",IF(E5<=C5,"GREEN",IF(E5<=B5,"AMBER","RED")))', '=IF(ISBLANK(E5),"PENDING PILOT",IF(E5<=C5,"SCALE",IF(E5<=B5,"ITERATE","STOP")))', "0.000%"),
        ("500+ Reviews per Fraud Found", "=Analysis!F31", 150, None, None, "Abort if queue backlog > 24 hours", '=IF(ISBLANK(E6),"PENDING",IF(E6<=C6,"GREEN",IF(E6<=B6,"AMBER","RED")))', '=IF(ISBLANK(E6),"PENDING PILOT",IF(E6<=C6,"SCALE",IF(E6<=B6,"ITERATE","STOP")))', "#,##0.0"),
        ("500+ Fraud Value (2-day eq.)", "=Analysis!G10", "=Analysis!G10*0.60", None, None, "Holdout vs Treatment 50/50 split", '=IF(ISBLANK(E7),"PENDING",IF(E7<=C7,"GREEN",IF(E7<=B7,"AMBER","RED")))', '=IF(ISBLANK(E7),"PENDING PILOT",IF(E7<=C7,"SCALE",IF(E7<=B7,"ITERATE","STOP")))', "#,##0.00"),
    ]
    for idx, (m, b_f, t_f, pc, pt, sr, rag_f, dec_f, nfmt) in enumerate(pil_rows):
        r = 5 + idx
        ws_pil.cell(r, 1, m).font = F_BOLD
        cb = ws_pil.cell(r, 2, b_f); cb.number_format = nfmt
        ct = ws_pil.cell(r, 3, t_f); ct.number_format = nfmt
        c_pc = ws_pil.cell(r, 4, pc); c_pc.fill = FILL_INPUT; c_pc.number_format = nfmt
        c_pt = ws_pil.cell(r, 5, pt); c_pt.fill = FILL_INPUT; c_pt.number_format = nfmt
        ws_pil.cell(r, 6, sr)
        ws_pil.cell(r, 7, rag_f).alignment = Alignment(horizontal="center")
        ws_pil.cell(r, 8, dec_f).alignment = Alignment(horizontal="center")
        for c_i in range(1, 9): ws_pil.cell(r, c_i).border = BORDER_BOX
    ws_pil.freeze_panes = "A5"

    # ---------------- 6. Checks ----------------
    style_banner(ws_chk, 5, "Checks — Automated Formula Reconciliation",
                 "All checks compare live Excel formulas against verified source counts. Every row must show PASS.")
    chk_hdrs = ["Test ID", "Check Description", "Expected / Rule", "Actual (Formula)", "Status"]
    for c_i, h in enumerate(chk_hdrs, 1):
        cell = ws_chk.cell(4, c_i, h)
        cell.font = F_HDR
        cell.fill = FILL_HDR
    checks = [
        ("CHK-01", "Total transactions match KPI summary", "=Data_KPIs!B2", "=Analysis!B11", '=IF(ABS(D5-C5)<0.01,"PASS","FAIL")', "#,##0"),
        ("CHK-02", "Total fraud cases match KPI summary", "=Data_KPIs!B3", "=Analysis!D11", '=IF(ABS(D6-C6)<0.01,"PASS","FAIL")', "#,##0"),
        ("CHK-03", "Total fraud value matches KPI summary", "=Data_KPIs!B7", "=Analysis!G11", '=IF(ABS(D7-C7)<0.01,"PASS","FAIL")', "#,##0.00"),
        ("CHK-04", "Total transaction value matches KPI summary", "=Data_KPIs!B6", "=Analysis!I11", '=IF(ABS(D8-C8)<0.05,"PASS","FAIL")', "#,##0.00"),
        ("CHK-05", "Period table transactions sum to 283,726", "=Analysis!B11", "=Analysis!B23", '=IF(D9=C9,"PASS","FAIL")', "#,##0"),
        ("CHK-06", "Period table fraud cases sum to 473", "=Analysis!D11", "=Analysis!C23", '=IF(D10=C10,"PASS","FAIL")', "#,##0"),
        ("CHK-07", "Quiet hours + other 40 hours sum to 283,726", "=Analysis!B11", "=SUM(Analysis!B39:B40)", '=IF(D11=C11,"PASS","FAIL")', "#,##0"),
        ("CHK-08", "Exact-amount table sums to 473 fraud cases", "=Analysis!D11", "=SUM(Analysis!C35:C38)", '=IF(D12=C12,"PASS","FAIL")', "#,##0"),
        ("CHK-09", "Band transaction shares sum to 100%", 1.0, "=Analysis!C11", '=IF(ABS(D13-C13)<0.0001,"PASS","FAIL")', "0.0%"),
        ("CHK-10", "Band fraud value shares sum to 100%", 1.0, "=Analysis!H11", '=IF(ABS(D14-C14)<0.0001,"PASS","FAIL")', "0.0%"),
        ("CHK-11", "No negative transaction or fraud counts", 0, "=MIN(Analysis!B6:B10,Analysis!D6:D10)", '=IF(D15>=C15,"PASS","FAIL")', "#,##0"),
        ("CHK-12", "Threshold >500 matches 500+ band count", "=Analysis!B10", "=Analysis!B31", '=IF(D16=C16,"PASS","FAIL")', "#,##0"),
        ("CHK-13", "R1+R2+R3 baseline value <= total fraud value", "=Analysis!G11", "=Impact_Calculator!G24", '=IF(D17<=C17,"PASS","FAIL")', "#,##0.00"),
        ("CHK-14", "All pilot durations >= 7-day weekly cycle", 7, "=MIN(Impact_Calculator!I20:I23)", '=IF(D18>=C18,"PASS","FAIL")', "#,##0"),
    ]
    for idx, (tid, desc, exp_f, act_f, st_f, fmt) in enumerate(checks):
        r = 5 + idx
        ws_chk.cell(r, 1, tid).font = F_BOLD
        ws_chk.cell(r, 2, desc).font = F_BODY
        c_e = ws_chk.cell(r, 3, exp_f)
        c_a = ws_chk.cell(r, 4, act_f)
        c_s = ws_chk.cell(r, 5, st_f)
        c_e.number_format = fmt
        c_a.number_format = fmt
        c_s.font = F_PASS
        c_s.fill = FILL_PASS
        c_s.alignment = Alignment(horizontal="center")
        for c_i in range(1, 6):
            ws_chk.cell(r, c_i).border = BORDER_BOX
    ws_chk.cell(20, 1, "OVERALL AUDIT STATUS").font = F_BOLD
    c_ov = ws_chk.cell(20, 5, '=IF(COUNTIF(E5:E18,"FAIL")=0,"ALL PASS","CHECK FAILURES")')
    c_ov.font = F_PASS
    c_ov.fill = FILL_PASS
    c_ov.alignment = Alignment(horizontal="center")
    ws_chk.freeze_panes = "A5"

    # ---------------- 7. Data_Notes ----------------
    style_banner(ws_notes, 3, "Data_Notes — Lineage, Cleaning Steps and Caveats",
                 "Documents how the dataset was prepared and why aggregated tables are embedded here.")
    notes = [
        ("Topic", "Detail", "Implication for Decisions"),
        ("Source dataset", "ULB Machine Learning Group (Kaggle Credit Card Fraud Detection), Sept 2013, European cardholders.", "Learning project on public data; not a specific bank's production extract."),
        ("Cleaning applied", "1,081 exact duplicate rows across all 31 columns removed (19 were fraud). Zero missing values. Zero amounts kept.", "Final clean base = 283,726 transactions, 473 fraud, 58,591.39 fraud value."),
        ("Aggregated tables note", "This workbook loads aggregated CSV tables from Data/ rather than the 283,726-row fraud_cleaned.csv.", "Keeps file light and fast; row-level verification lives in Python and SQL."),
        ("Time column caveat", "Time is elapsed seconds (0 to 172,792s = ~48 hours), NOT wall-clock time.", "Do not label low-traffic windows as 'night' without real timestamps."),
        ("PCA features (V1-V28)", "Anonymised principal components with no business meaning.", "Cannot turn V17/V14/V12 into business rules without raw attributes."),
        ("Missing fields", "No merchant ID, card/customer ID, channel, currency unit, review cost, or chargeback fee.", "Cost, recovery rate, and daily volume in Impact_Calculator are labelled assumptions."),
    ]
    for r_i, row in enumerate(notes, 4):
        for c_i, val in enumerate(row, 1):
            cell = ws_notes.cell(r_i, c_i, val)
            cell.border = BORDER_BOX
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if r_i == 4:
                cell.font = F_HDR
                cell.fill = FILL_HDR
            else:
                cell.font = F_BOLD if c_i == 1 else F_BODY
    ws_notes.freeze_panes = "A5"

    # Column widths for presentation sheets
    for ws in wb.worksheets:
        autofit(ws)
    ws_dash.column_dimensions["A"].width = 22
    ws_dash.column_dimensions["C"].width = 22
    ws_dash.column_dimensions["E"].width = 22
    ws_dash.column_dimensions["G"].width = 22
    ws_dash.column_dimensions["I"].width = 22
    ws_ins.column_dimensions["B"].width = 48
    ws_ins.column_dimensions["C"].width = 46
    ws_ins.column_dimensions["E"].width = 36
    ws_imp.column_dimensions["B"].width = 40
    ws_imp.column_dimensions["C"].width = 52
    ws_notes.column_dimensions["B"].width = 52
    ws_notes.column_dimensions["C"].width = 48

    wb.save(OUT_PATH)
    print(f"Saved {OUT_PATH} successfully.")


if __name__ == "__main__":
    main()
