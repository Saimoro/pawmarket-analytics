from __future__ import annotations

import json
from copy import copy
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.workbook.properties import CalcProperties
from openpyxl.styles import Alignment

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "PawMarket_Project_Kickoff_v0.5.0.xlsx"
FINDINGS = ROOT / "artifacts" / "findings_2025.json"
OUT = ROOT / "PawMarket_Project_Kickoff_v0.5.1.xlsx"

with FINDINGS.open(encoding="utf-8") as f:
    data = json.load(f)
monthly = data["monthly"]
assert data["seed"] == 20261209 and data["qa_passed"] == 22 and len(monthly) == 12

wb = load_workbook(BASE)
ws = wb["Event-level Findings"]

if "Event-level Monthly" in wb.sheetnames:
    del wb["Event-level Monthly"]
monthly_ws = wb.create_sheet("Event-level Monthly", wb.sheetnames.index("Event-level Findings") + 1)
monthly_ws.merge_cells("A1:F1")
monthly_ws.merge_cells("A2:F2")
monthly_ws["A1"] = "PAWMARKET | 2025 EVENT-LEVEL MONTHLY DATA"
monthly_ws["A2"] = (
    "Seed 20261209 • 15 linked source tables • 257,018 rows • 22/22 QA checks • USD. "
    "Financial metrics use successful-delivery month; on-time rate uses dispatch month."
)
for cell in monthly_ws[1]:
    if cell.column <= 6:
        cell._style = copy(ws.cell(1, cell.column)._style)
        cell.alignment = copy(ws.cell(1, cell.column).alignment)
for cell in monthly_ws[2]:
    if cell.column <= 6:
        cell._style = copy(ws.cell(2, cell.column)._style)
        cell.alignment = copy(ws.cell(2, cell.column).alignment)
monthly_ws.row_dimensions[1].height = 28
monthly_ws.row_dimensions[2].height = 34

headers = [
    "Month", "Net revenue ($)", "Operating profit ($)",
    "Operating margin", "Delivery operating cost ($)", "On-time delivery rate"
]
for col, value in enumerate(headers, 1):
    c = monthly_ws.cell(4, col, value)
    c._style = copy(ws.cell(9, col)._style)
    c.alignment = copy(ws.cell(9, col).alignment)
monthly_ws.row_dimensions[4].height = 32

for i, item in enumerate(monthly, start=5):
    vals = [
        item["month"], item["net_revenue"], item["operating_profit"],
        item["operating_margin"], item["delivery_cost"], item["on_time_rate"]
    ]
    for col, value in enumerate(vals, 1):
        c = monthly_ws.cell(i, col, value)
        c._style = copy(ws.cell(10 + ((i - 5) % 10), min(col, 6))._style)
        c.alignment = copy(ws.cell(10 + ((i - 5) % 10), min(col, 6)).alignment)
    monthly_ws.cell(i, 2).number_format = '$#,##0.00;[Red]($#,##0.00)'
    monthly_ws.cell(i, 3).number_format = '$#,##0.00;[Red]($#,##0.00)'
    monthly_ws.cell(i, 4).number_format = '0.00%'
    monthly_ws.cell(i, 5).number_format = '$#,##0.00;[Red]($#,##0.00)'
    monthly_ws.cell(i, 6).number_format = '0.00%'
    monthly_ws.row_dimensions[i].height = 24

monthly_ws.merge_cells("A19:F19")
monthly_ws["A19"] = "METRIC BASIS AND CAVEATS"
monthly_ws["A19"]._style = copy(ws["A22"]._style)
monthly_ws.merge_cells("A20:F20")
monthly_ws["A20"] = (
    "Q01 financials are grouped by successful-delivery month. "
    "Q12 on-time performance is grouped by dispatch month; the month basis differs."
)
monthly_ws["A20"]._style = copy(ws["A23"]._style)
monthly_ws["A20"].alignment = Alignment(wrap_text=True, vertical="center")
monthly_ws.merge_cells("A21:F21")
monthly_ws["A21"] = (
    "Q01 and Q12 are filtered to 2025. January 2025 has a left-boundary effect because "
    "there are no December 2024 orders in the generated history, while full-month fixed costs are present."
)
monthly_ws["A21"]._style = copy(ws["A23"]._style)
monthly_ws["A21"].alignment = Alignment(wrap_text=True, vertical="center")
monthly_ws.row_dimensions[20].height = 42
monthly_ws.row_dimensions[21].height = 42
monthly_ws.freeze_panes = "A5"
monthly_ws.auto_filter.ref = "A4:F16"
for col, width in {"A": 16, "B": 21, "C": 22, "D": 18, "E": 27, "F": 23}.items():
    monthly_ws.column_dimensions[col].width = width
monthly_ws.sheet_view.showGridLines = False

ws["A2"] = (
    "Seed 20261209 • 2025-01 to 2025-12 • 15 linked source tables • "
    "257,018 rows • 22/22 QA checks • USD"
)
ws["A5"] = (
    "From the February–September to October–December monthly averages, net revenue grew 4.3%, "
    "but operating profit fell 39.1% and operating margin contracted 1.35 percentage points. "
    "Average delivery operating cost rose 14.8%, while on-time performance declined 7.04 points. "
    "This is a weakening-quality-of-growth signal, not proof of a single cause. M01-to-M12 endpoint "
    "changes are not the primary trend comparison because January 2025 has a left-boundary effect."
)
ws["A5"].alignment = Alignment(wrap_text=True, vertical="center")
ws.row_dimensions[5].height = 70

headers = ["Metric", "Feb–Sep avg", "Oct–Dec avg", "Change", "Interpretation", "Evidence status"]
for col, value in enumerate(headers, 1):
    c = ws.cell(9, col, value)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

period_rows = [
    ("Net revenue", "B", "Revenue grew modestly across comparable periods.", "percent"),
    ("Operating profit", "C", "Average monthly operating profit declined despite revenue growth.", "percent"),
    ("Operating margin", "D", "Average operating margin contracted by 1.35 percentage points.", "pp"),
    ("Delivery operating cost", "E", "Average monthly delivery operating cost increased.", "percent"),
    ("On-time delivery rate", "F", "Service reliability weakened across the comparable periods.", "pp"),
]
for row, (label, col, interpretation, change_type) in enumerate(period_rows, start=10):
    ws.cell(row, 1, label)
    ws.cell(row, 2, f"=AVERAGE('Event-level Monthly'!{col}6:{col}13)")
    ws.cell(row, 3, f"=AVERAGE('Event-level Monthly'!{col}14:{col}16)")
    if change_type == "percent":
        ws.cell(row, 4, f"=IFERROR(C{row}/B{row}-1,0)")
    else:
        ws.cell(row, 4, f"=(C{row}-B{row})*100")
    ws.cell(row, 5, interpretation)
    ws.cell(row, 6, "2025-only SQL output; CI-validated")
    if label in ("Net revenue", "Operating profit", "Delivery operating cost"):
        ws.cell(row, 2).number_format = '$#,##0.00;[Red]($#,##0.00)'
        ws.cell(row, 3).number_format = '$#,##0.00;[Red]($#,##0.00)'
    else:
        ws.cell(row, 2).number_format = "0.00%"
        ws.cell(row, 3).number_format = "0.00%"
    ws.cell(row, 4).number_format = (
        '0.0%;[Red](0.0%)' if change_type == "percent"
        else '0.00" pp";[Red](0.00" pp")'
    )
    ws.row_dimensions[row].height = 38

endpoint_headers = [
    "Endpoint reference (not trend)", "M01", "M12",
    "Change", "Interpretation", "Evidence status"
]
for col, value in enumerate(endpoint_headers, 1):
    c = ws.cell(15, col, value)
    c._style = copy(ws.cell(9, col)._style)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
ws.row_dimensions[15].height = 32

endpoint_rows = [
    ("Net revenue", "B", "Revenue endpoint increased.", "percent"),
    ("Operating profit", "C", "M01 is boundary-affected; do not infer a full-year recovery.", "percent"),
    ("Operating margin", "D", "Endpoint movement is distorted by the January boundary effect.", "pp"),
    ("Delivery operating cost", "E", "Delivery cost was higher at the year-end endpoint.", "percent"),
    ("On-time delivery rate", "F", "On-time rate declined from M01 to M12.", "pp"),
]
for row, (label, col, interpretation, change_type) in enumerate(endpoint_rows, start=16):
    ws.cell(row, 1, label)
    ws.cell(row, 2, f"='Event-level Monthly'!{col}5")
    ws.cell(row, 3, f"='Event-level Monthly'!{col}16")
    if change_type == "percent":
        ws.cell(row, 4, f"=IFERROR(C{row}/B{row}-1,0)")
    else:
        ws.cell(row, 4, f"=(C{row}-B{row})*100")
    ws.cell(row, 5, interpretation)
    ws.cell(row, 6, "2025-only SQL output; CI-validated")
    if label in ("Net revenue", "Operating profit", "Delivery operating cost"):
        ws.cell(row, 2).number_format = '$#,##0.00;[Red]($#,##0.00)'
        ws.cell(row, 3).number_format = '$#,##0.00;[Red]($#,##0.00)'
    else:
        ws.cell(row, 2).number_format = "0.00%"
        ws.cell(row, 3).number_format = "0.00%"
    ws.cell(row, 4).number_format = (
        '0.0%;[Red](0.0%)' if change_type == "percent"
        else '0.00" pp";[Red](0.00" pp")'
    )
    ws.row_dimensions[row].height = 38

for row in list(range(10, 15)) + list(range(16, 21)):
    source_row = 10 + ((row - 10) % 10)
    for col in range(1, 7):
        ws.cell(row, col)._style = copy(ws.cell(source_row, col)._style)
        ws.cell(row, col).alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 38
for row, (_, _, _, change_type) in enumerate(period_rows, start=10):
    ws.cell(row, 4).number_format = (
        '0.0%;[Red](0.0%)' if change_type == "percent"
        else '0.00" pp";[Red](0.00" pp")'
    )
    if row in (10, 11, 13):
        ws.cell(row, 2).number_format = '$#,##0.00;[Red]($#,##0.00)'
        ws.cell(row, 3).number_format = '$#,##0.00;[Red]($#,##0.00)'
    else:
        ws.cell(row, 2).number_format = "0.00%"
        ws.cell(row, 3).number_format = "0.00%"
for row, (label, _, _, change_type) in enumerate(endpoint_rows, start=16):
    ws.cell(row, 4).number_format = (
        '0.0%;[Red](0.0%)' if change_type == "percent"
        else '0.00" pp";[Red](0.00" pp")'
    )
    if label in ("Net revenue", "Operating profit", "Delivery operating cost"):
        ws.cell(row, 2).number_format = '$#,##0.00;[Red]($#,##0.00)'
        ws.cell(row, 3).number_format = '$#,##0.00;[Red]($#,##0.00)'
    else:
        ws.cell(row, 2).number_format = "0.00%"
        ws.cell(row, 3).number_format = "0.00%"

ws["A23"] = (
    "The comparable-period results show revenue growth (+4.3%) alongside lower average monthly operating profit "
    "(−39.1%) and margin (−1.35 pp). Average delivery operating cost rose 14.8%, while on-time performance "
    "fell 7.04 pp. This supports a weakening-quality-of-growth interpretation, but it does not prove that "
    "the delivery-model shift caused the financial or service changes."
)
ws["A23"].alignment = Alignment(wrap_text=True, vertical="center")
ws.row_dimensions[23].height = 72
ws["A27"] = (
    "Do not expand or reverse the in-house model based on aggregate trends alone. Compare fulfillment models "
    "using fully loaded cost per successful delivery, on-time and failure rates, compensation per delivery, "
    "and courier hours/productivity. Segment by month and delivery area, account for order volume and customer "
    "or product mix, and evaluate contribution profit alongside customer experience."
)
ws["A27"].alignment = Alignment(wrap_text=True, vertical="center")
ws.row_dimensions[27].height = 76
ws["A32"] = (
    "This sheet reports the full event-level synthetic dataset. Q01 financials are grouped by successful-delivery "
    "month; Q12 on-time performance is grouped by dispatch month. Both outputs are restricted to 2025. January "
    "2025 is left-boundary affected because the generated history contains no December 2024 orders. The Financial "
    "Model and three original dashboards remain illustrative scenario outputs, not the same ledger as these "
    "event-level findings. Do not mix the two layers or infer causation from aggregate trends."
)
ws["A32"].alignment = Alignment(wrap_text=True, vertical="center")
ws.row_dimensions[32].height = 88
ws.sheet_view.showGridLines = False

fm = wb["Financial Model"]
for col in range(2, 14):
    letter = get_column_letter(col)
    fm.cell(31, col, f"=SUM({letter}17,{letter}22,{letter}26:{letter}30)")
fm["N31"] = "=SUM(B31:M31)"

tt = wb["Task Tracker"]
if tt["A2"].value and "v0.5.0" in str(tt["A2"].value):
    tt["A2"] = str(tt["A2"].value).replace("v0.5.0", "v0.5.1")
tt["A2"] = (
    "Updated for v0.5.1. Event-level data, 22/22 QA checks, all 13 PostgreSQL queries and the workbook refresh are complete; "
    "campaign/retention deep-dives and final synthesis remain in progress."
)
tt["E16"] = (
    "22 automated QA checks pass on the full generated dataset; all 13 analytical SQL queries execute successfully "
    "against PostgreSQL 16.2. Q01/Q12 values reconcile to the reproducible 2025 findings refresh."
)
tt["E17"] = (
    "Comparable-period business and delivery findings are calculated and SQL-validated; deeper paid acquisition, "
    "cohort retention and alternative-driver analysis remain open."
)
tt["E18"] = (
    "Event-level Findings and Event-level Monthly sheets are refreshed; the scenario contribution bridge includes "
    "net shipping revenue. Original dashboards remain scenario prototypes; full dashboard integration remains open."
)
analysis = wb["Analysis Plan"]
analysis["E6"] = "Done"
decisions = wb["Decision Log"]
decisions["C19"] = (
    "Use 2025-01-01 through 2025-12-31 as the 12-month order/reporting period; event timestamps may cross into January 2026."
)
decisions["D19"] = "Confirmed"
decisions["E19"] = (
    "Applied to seed 20261209. Q01 and Q12 explicitly filter month_start to calendar year 2025; January 2025 remains left-boundary affected."
)
decisions["C20"] = "Use America/Chicago consistently for generated event timestamps."
decisions["D20"] = "Confirmed"
decisions["E20"] = "Applied consistently by the generator and reflected in the data model."
decisions["E14"] = (
    "The corrected scenario bridge includes net shipping revenue. All 12 scenario months now exceed the proposed 3%–6% reference range; "
    "review assumptions separately rather than omitting shipping revenue."
)
decisions["E27"] = (
    "Corrected scenario result: net revenue grows about 16.5%, operating profit about 7.2%, and operating margin compresses about 0.61 pp "
    "from M01 to M12. This is only the illustrative scenario, not an event-level conclusion."
)
wb.properties.title = "PawMarket Project Kickoff v0.5.1"
wb.properties.subject = "2025 event-level findings refresh and scenario financial bridge correction"
wb.calculation = CalcProperties(calcMode="auto", fullCalcOnLoad=True, forceFullCalc=True)

wb.save(OUT)
print(OUT)
