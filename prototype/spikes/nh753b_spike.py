Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
"""Exploratory spike: reproduces the preliminary findings on the NH-753B sample DPR.

Usage:  python prototype/spikes/nh753b_spike.py [path/to/data/raw]
Needs:  openpyxl, poppler-utils (pdftotext)

This is throwaway exploration code. The production engine lives in prototype/margdrishti_nhai/.
"""
from __future__ import annotations

import collections
import re
import subprocess
import sys
from pathlib import Path

import openpyxl

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "data" / "raw")
TCS_PDF = ROOT / "Typical Cross Sections" / "TCS Schedule NH-753B (02-09-2026).pdf"
SCHED_B = ROOT / "Technical Schedules (PDF Files)" / "Schedule B (NH-753B).pdf"
SCHED_D = ROOT / "Technical Schedules (PDF Files)" / "Schedule D (NH-753B).pdf"
DPR = ROOT / "Reports" / "NH 753B Draft DPR (Main Report)-R1.pdf"
EST = ROOT / "PATSC Documents" / "Cost Estimate - Road works (R4) (15.09.2026).xlsx"

CH_RE = r"(\d{3}\+\d{3})"


def ch(s: str) -> float:
    km, m = s.split("+")
    return int(km) * 1000 + float(m)


def pdf_text(path: Path, first: int | None = None, last: int | None = None) -> str:
    cmd = ["pdftotext", "-layout"]
    if first:
        cmd += ["-f", str(first)]
    if last:
        cmd += ["-l", str(last)]
    return subprocess.run(cmd + [str(path), "-"], capture_output=True, text=True, check=True).stdout


def section(text: str, start: str, end: str) -> str:
    i = text.find(start)
    return text[i : text.find(end, i + 1)] if i >= 0 else ""


def money(s: str) -> int:
    return int(s.replace(",", ""))


def main() -> None:
    # ---- SV-TCS-001/002/003: TCS schedule internal checks -------------------------
    tcs = []
    for line in pdf_text(TCS_PDF).splitlines():
        m = re.match(rf"\s*(\d+)\s+{CH_RE}\s+{CH_RE}\s+(\d+)\s+(TCS-\w+)\s*(.*)", line)
        if m:
            tcs.append(dict(sr=int(m[1]), f=ch(m[2]), t=ch(m[3]), L=int(m[4]), code=m[5], desc=m[6].strip()))
    print(f"[SV-TCS] {len(tcs)} rows, {tcs[0]['f']:.0f} -> {tcs[-1]['t']:.0f}, sum={sum(r['L'] for r in tcs)} m")
    issues = 0
    for a, b in zip(tcs, tcs[1:]):
        if a["t"] != b["f"]:
            issues += 1
            print(f"   GAP/OVERLAP between rows {a['sr']} and {b['sr']}")
    for r in tcs:
        if abs((r["t"] - r["f"]) - r["L"]) > 0.5:
            issues += 1
            print(f"   LENGTH MISMATCH row {r['sr']}")
    print(f"   -> {'PASS' if issues == 0 else f'{issues} issue(s)'}")

    # ---- XD-STR-002: grade-separated structures vs TCS approach type --------------
    b_text = pdf_text(SCHED_B)
    for name, start, end in [("VUP", "2.9.2 Vehicle Underpasses", "2.9.3"),
                             ("LVUP", "2.9.3 Light Vehicle", "2.9.4"),
                             ("Flyover", "2.9.8 Flyovers", "2.10")]:
        for c in re.findall(rf"^\s*\d+\s+{CH_RE}", section(b_text, start, end), re.M):
            row = next((r for r in tcs if r["f"] <= ch(c) < r["t"]), None)
            ok = row and re.match(r"TCS-(8|9|13)", row["code"])
            if not ok:
                print(f"[XD-STR-002] {name} @ {c} lies in {row['code'] if row else 'NO ROW'} "
                      f"(row {row['sr'] if row else '-'}: {row['desc'] if row else ''})")

    # ---- SV-SCH-002: Schedule D manual reference ----------------------------------
    d_text = pdf_text(SCHED_D)
    if "SP: 73" in d_text or "SP:73" in d_text:
        print("[SV-SCH-002] Schedule D cites IRC:SP:73 (two-laning manual) in a four-laning project")

    # ---- Excel workbook checks -----------------------------------------------------
    wb_v = openpyxl.load_workbook(EST, read_only=True, data_only=True)
    wb_f = openpyxl.load_workbook(EST, read_only=True)

    errs: collections.Counter = collections.Counter()
    for ws in wb_v.worksheets:
        for row in ws.iter_rows(values_only=True):
            for v in row:
                if isinstance(v, str) and v.strip() in {"#REF!", "#N/A", "#DIV/0!", "#VALUE!", "#NAME?"}:
                    errs[ws.title] += 1
    print(f"[AR-XLS-001] {sum(errs.values())} formula-error cells; top: {errs.most_common(5)}")

    x_rows = [(r[1], r[2]) for r in wb_v["TCS Schedule"].iter_rows(min_row=7, values_only=True)
              if isinstance(r[1], (int, float)) and isinstance(r[2], (int, float))]
    print(f"[XD-TCS-002] workbook 'TCS Schedule': {len(x_rows)} rows, {min(f for f, _ in x_rows):.0f} -> "
          f"{max(t for _, t in x_rows):.0f}  vs PDF {len(tcs)} rows, {tcs[0]['f']:.0f} -> {tcs[-1]['t']:.0f}")

    na_lookups: collections.Counter = collections.Counter()
    for sheet in wb_f.sheetnames:
        for rf, rv in zip(wb_f[sheet].iter_rows(), wb_v[sheet].iter_rows()):
            for cf, cv in zip(rf, rv):
                if isinstance(cf.value, str) and "'TCS Schedule'!" in cf.value and cv.value == "#N/A":
                    na_lookups[sheet] += 1
    print(f"[XD-EST-001] lookups into 'TCS Schedule' returning #N/A: {dict(na_lookups)}")

    # ---- XD-COST-001: DPR Table 10-1 vs RECAP (HAM) --------------------------------
    dpr = pdf_text(DPR, 51, 52)
    dpr_total = money(re.search(r"Total Project Cost \(B\+C\+D\+E\):\s+Rs\. ([\d,]+)", dpr)[1])
    recap = {}
    recap_total = None
    for r in wb_v["RECAP (HAM)"].iter_rows(values_only=True):
        if isinstance(r[1], str) and r[1].startswith("Sub Estimate No.") and isinstance(r[2], (int, float)):
            recap[r[1].split(":")[0].strip()] = r[2]
        labels = [c for c in r[:2] if isinstance(c, str)]
        if any(lbl.startswith("Total Project Cost") for lbl in labels):
            recap_total = next(v for v in r[1:] if isinstance(v, (int, float)))
    print(f"[XD-COST-001] Total Project Cost: DPR Rs {dpr_total:,} vs workbook Rs {recap_total:,.0f} "
          f"-> diff Rs {dpr_total - recap_total:,.0f}")
    for m in re.finditer(r"(Sub Estimate No\. \d+[A-Z]?)\s*:.*?Rs\. ([\d,]+)", dpr, re.S):
        key, amt = m[1], money(m[2])
        if key in recap and abs(recap[key] - amt) > 1:
            print(f"   {key}: DPR Rs {amt:,} vs workbook Rs {recap[key]:,.0f} (diff Rs {amt - recap[key]:,.0f})")


if __name__ == "__main__":
    main()
