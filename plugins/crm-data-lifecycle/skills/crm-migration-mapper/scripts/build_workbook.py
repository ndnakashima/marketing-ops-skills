#!/usr/bin/env python3
"""CRM Migration Mapper: build the migration mapping workbook from a JSON spec.

By Naomi D. Nakashima, helpmenaomi.com. Requires openpyxl (pip install openpyxl).

  python3 build_workbook.py mapping.json --out migration-map.xlsx
"""
import argparse, json, os, re, sys
from collections import Counter

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.utils import get_column_letter
except ImportError:
    sys.exit("openpyxl is required: pip install openpyxl")

HEAD = PatternFill("solid", fgColor="1F1D1A")
HFONT = Font(bold=True, color="FFFFFF")
RULE = Border(bottom=Side(style="thin", color="D4CFC7"))
DECISIONS = ["migrate", "transform", "merge", "create", "leave behind", "undecided"]
STATUS = ["not started", "in progress", "done", "blocked"]

TABS = {
    "Objects": [("source", "Source object", 24), ("target", "Target object", 24), ("records", "Records", 12),
                ("notes", "Notes", 60)],
    "Fields": [("object", "Object", 16), ("source_field", "Source field", 28), ("source_type", "Source type", 14),
               ("target_field", "Target field", 32), ("target_type", "Target type", 14), ("transform", "Transform rule", 40),
               ("decision", "Decision", 14), ("owner", "Owner", 18), ("status", "Status", 14), ("notes", "Notes", 40)],
    "Picklists": [("field", "Field", 24), ("source_value", "Source value", 28), ("target_value", "Target value", 28),
                  ("notes", "Notes", 40)],
    "Leave behind": [("item", "Item", 34), ("reason", "Reason", 50), ("archive", "Where it's archived", 34)],
    "Cutover checklist": [("phase", "Phase", 12), ("task", "Task", 70), ("owner", "Owner", 18), ("due", "Due", 12),
                          ("status", "Status", 14)],
    "Open questions": [("question", "Question", 60), ("owner", "Owner", 20), ("needed_by", "Needed by", 14),
                       ("answer", "Answer", 50)],
}
KEYS = {"Objects": "objects", "Fields": "fields", "Picklists": "picklists", "Leave behind": "leave_behind",
        "Cutover checklist": "checklist", "Open questions": "questions"}


def default_checklist():
    p = os.path.join(os.path.dirname(__file__), "..", "references", "cutover-checklist.md")
    out = []
    try:
        for line in open(p, encoding="utf-8"):
            m = re.match(r"^\|\s*(Before|Cutover|After)\s*\|\s*(.+?)\s*\|$", line)
            if m:
                out.append({"phase": m.group(1), "task": m.group(2)})
    except OSError:
        pass
    return out


def sheet(wb, name, cols, rows):
    ws = wb.create_sheet(name)
    for c, (_, label, w) in enumerate(cols, start=1):
        cell = ws.cell(row=1, column=c, value=label)
        cell.fill, cell.font = HEAD, HFONT
        cell.alignment = Alignment(vertical="center")
        ws.column_dimensions[get_column_letter(c)].width = w
    for r, row in enumerate(rows, start=2):
        for c, (k, _, _) in enumerate(cols, start=1):
            v = row.get(k, "")
            if k == "status" and not v:
                v = "not started"
            if k == "decision" and not v:
                v = "undecided"
            cell = ws.cell(row=r, column=c, value=v)
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            cell.border = RULE
    ws.freeze_panes = "A2"
    last = max(2, len(rows) + 1)
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{last}"
    for k, values in (("decision", DECISIONS), ("status", STATUS)):
        idx = [i for i, (key, _, _) in enumerate(cols, start=1) if key == k]
        if idx:
            dv = DataValidation(type="list", formula1='"' + ",".join(values) + '"', allow_blank=True)
            col = get_column_letter(idx[0])
            dv.add(f"{col}2:{col}{max(last, 500)}")
            ws.add_data_validation(dv)
    return ws


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--out", default="migration-map.xlsx")
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding="utf-8"))
    if not spec.get("checklist"):
        spec["checklist"] = default_checklist()

    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 60
    ws["A1"] = spec.get("project", "CRM migration")
    ws["A1"].font = Font(bold=True, size=16)
    info = [("Source", spec.get("source", "")), ("Target", spec.get("target", "")), ("Cutover date", spec.get("cutover", ""))]
    for i, (k, v) in enumerate(info, start=3):
        ws.cell(row=i, column=1, value=k).font = Font(bold=True)
        ws.cell(row=i, column=2, value=v)
    for name, cols in TABS.items():
        sheet(wb, name, cols, spec.get(KEYS[name], []))
    # live counts on the summary
    r = len(info) + 4
    ws.cell(row=r, column=1, value="Fields by decision").font = Font(bold=True)
    n = len(spec.get("fields", [])) + 1
    for i, d in enumerate(DECISIONS, start=r + 1):
        ws.cell(row=i, column=1, value=d)
        ws.cell(row=i, column=2, value=f'=COUNTIF(Fields!G2:G2000,"{d}")')
    r = r + len(DECISIONS) + 2
    for label, formula in (("Picklist values to map", f"=COUNTA(Picklists!B2:B2000)"),
                           ("Picklist values with no target", f'=COUNTIFS(Picklists!B2:B2000,"<>",Picklists!C2:C2000,"")'),
                           ("Open questions", f"=COUNTA('Open questions'!A2:A2000)"),
                           ("Checklist tasks done", f"=COUNTIF('Cutover checklist'!E2:E2000,\"done\")&\" of \"&COUNTA('Cutover checklist'!B2:B2000)")):
        ws.cell(row=r, column=1, value=label).font = Font(bold=True)
        ws.cell(row=r, column=2, value=formula)
        r += 1
    ws.cell(row=r + 1, column=1, value="Built with CRM Migration Mapper · helpmenaomi.com").font = Font(italic=True, color="777777")
    wb.save(a.out)
    c = Counter((f.get("decision") or "undecided") for f in spec.get("fields", []))
    print(f"Wrote {a.out}: {len(spec.get('objects', []))} objects, {len(spec.get('fields', []))} fields {dict(c)}, "
          f"{len(spec.get('picklists', []))} picklist values, {len(spec['checklist'])} checklist tasks")


if __name__ == "__main__":
    main()
