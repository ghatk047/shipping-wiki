#!/usr/bin/env python3
"""
find_stranded_pids.py — reconciles data/processes.json (tracker) against
data/Shipping_Process_Wiki.xlsx (Index sheet). Finds any PID marked Complete
in the tracker that has no matching Complete row in Excel — the signature
left behind when excel_record() crashes mid-write and the process gets
skipped forever by the normal --full/--count loop.

Read-only. Run from the project root:
    python3 find_stranded_pids.py
"""
import json
from pathlib import Path
from openpyxl import load_workbook

tr = json.loads(Path("data/processes.json").read_text(encoding="utf-8"))
complete_in_tracker = {pid for pid, rec in tr.items() if rec.get("status") == "Complete"}

wb = load_workbook("data/Shipping_Process_Wiki.xlsx", read_only=True)
idx = wb["Index"]
complete_in_excel = {
    row[0] for row in idx.iter_rows(min_row=2, values_only=True) if row[4] == "Complete"
}

missing = sorted(complete_in_tracker - complete_in_excel)

print(f"tracker: {len(complete_in_tracker)} complete | excel: {len(complete_in_excel)} complete")
if not missing:
    print("Nothing stranded — tracker and Excel agree.")
else:
    print(f"\n{len(missing)} PID(s) marked Complete in the tracker but missing from Excel:")
    for pid in missing:
        print(f"  {pid}")
    print("\nEach one's page IS live on GitHub Pages (the crash happens after the push).")
    print("Regenerate each to backfill Excel and pick up the current-run fixes:")
    for pid in missing:
        print(f"  python3 scripts/generate_shipping_wiki.py --pid {pid} --force")
