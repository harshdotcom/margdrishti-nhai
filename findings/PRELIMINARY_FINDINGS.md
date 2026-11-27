Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
# Preliminary Findings: NH-753B Sample DPR

> **MACHINE-GENERATED. FOR OFFICER REVIEW.** Produced by the exploratory spike (`prototype/spikes/nh753b_spike.py`) on 27 Nov 2026. These findings show the approach works. Severity is *proposed*. Each item needs engineering judgement on **which** source is correct.
>
> Project: Upgradation of 2-lane to 4-lane, GJ/MH Border–Sagbara–Dediapada–Netrang section of NH-753B, Design Ch. 116+670 – 172+900 (56.230 km), HAM, Gujarat.

## Summary

| ID | Rule | Title | Severity |
|---|---|---|---|
| F-01 | XD-TCS-002 / XD-EST-001 | Estimate workbook lookups use a `TCS Schedule` sheet on a different chainage basis → 195 `#N/A` results | **Critical** |
| F-02 | XD-COST-001 | DPR Table 10-1 Total Project Cost ≠ estimate RECAP (HAM) by Rs 10,21,992 | **Major** |
| F-03 | SV-SCH-002 | Schedule D §2(a) cites IRC:SP:73-2018 (two-laning) for a four-laning project | **Major** |
| F-04 | AR-XLS-001 | 1,321 formula-error cells in the estimate workbook | **Major** |
| F-05 | XD-STR-002 | 2 LVUPs lie in normal-embankment TCS segments, with no underpass-approach TCS | **Major** |

---

### F-01 · Estimate quantities looked up against a stale TCS sheet: **Critical**
- **Evidence 1:** `Cost Estimate - Road works (R4) (15.09.2026).xlsx` → sheet `TCS Schedule`, rows 7–59: **53 rows, chainage 136100 → 170823**, entries such as "Six lane VUP approach" and "Retained section".
- **Evidence 2:** `TCS Schedule NH-753B (02-09-2026).pdf` p.1–5: **126 rows, 116+670 → 172+900**, Σ = 56,230 m, four-lane TCS-1…TCS-13B.
- **Evidence 3 (lineage):** e.g. `Ch. Retaining wall!H33` = `=+INDEX('TCS Schedule'!$E$6:$E$60, MATCH(B33,'TCS Schedule'!$C$6:$C$60,1)+1)` → **#N/A**; `Crash Barrier Qty!J4` = `=INDEX('TCS Schedule'!$E$7:$E$59, MATCH(C4,…,1),1)` → **#N/A**.
- **Extent:** lookups into `'TCS Schedule'` returning #N/A, by sheet: Ch. Retaining wall 136, Crash Barrier Qty 41, Minor Bridge 15, Grade Seperator 2, Railway Structures 1 (**195**).
- **Requirement:** quantities must derive from the approved TCS (Schedule B §2.10 / TCS Schedule dt 02-09-2026).
- **Why critical:** retaining-wall, crash-barrier and structure quantities, and so the cost submitted for approval, may rest on an inconsistent cross-section basis.
- **Suggested action:** replace the sheet with the approved TCS schedule (design chainage), re-run dependent lookups, and reconfirm the affected Abs/Mes quantities and the sub-estimates that consume them (Retaining Wall, Minor Bridges, Grade Separated Structures, and crash-barrier items); the exact roll-up path is traced by the formula graph in the production rule.

### F-02 · Cost summary mismatch between DPR and estimate workbook: **Major**
| Item | DPR Main Report Table 10-1 (pdf p.51–52) | Workbook `RECAP (HAM)` | Difference (Rs) |
|---|---|---|---|
| Sub-Estimate 8: Grade Separated Structure | 66,95,97,807 | 66,77,49,148 | +18,48,659 |
| Sub-Estimate 14: Junction Development | 2,78,53,706 | 2,78,47,783 | +5,923 |
| Sub-Estimate 17: Bus Bay | 78,84,312 | 90,10,982 | −11,26,670 |
| **Total Civil Cost** | 7,90,15,23,821 | 7,90,07,95,910 | +7,27,912 |
| **Total Project Cost (B+C+D+E)** | **12,52,68,32,365** | **12,52,58,10,373** | **+10,21,992** |

The civil-cost difference (+7,27,912) is exactly the sum of the three sub-estimate differences, and it carries through GST, IDC and centages to the total.
- **Suggested action:** reconcile DPR Table 10-1 with the final estimate revision (R4, 15.09.2026), and confirm which version PATSC appraised.

### F-03 · Wrong standards manual cited in Schedule D: **Major**
- **Evidence:** `Schedule D (NH-753B).pdf` p.1, §2(a): *"Manual of Specifications and Standards for Two Laning with Paved Shoulder … IRC: SP: 73 - 2018 referred to herein as the manual."*
- **Contra-evidence:** same document p.2, Annex-I §1: four-laning shall conform to **IRC:SP:84-2019**; the project title is "2-Lane to 4-Lane".
- **Risk:** a contractual ambiguity about which manual governs.
- **Suggested action:** amend §2(a) to IRC:SP:84-2019 (with amendments).

### F-04 · Formula errors in the estimate workbook: **Major**
- **Evidence:** 1,321 cells evaluate to `#REF!`, `#N/A`, `#DIV/0!`. Top sheets: `MEAS. OF FURNITURE` (264), `Mes-SR(Wid)` (145), `Summ-Junction` (140), `Ch. Retaining wall` (137), `CD Works` (132); `Normative` has 84 `#REF!`; `UTILITY` has 25 `#DIV/0!`.
- **Note:** some may sit in helper or unused areas. The production rule (AR-XLS-001) reports only errors that **flow into a total**, using the formula graph. The spike counts all.
- **Suggested action:** clean the workbook; confirm that no total depends on error cells.

### F-05 · LVUPs without underpass-approach cross sections: **Major (verify)**
| LVUP (Schedule B §2.9.3, pdf p.12) | TCS row containing it (TCS Schedule pdf p.2) |
|---|---|
| 136+310 | Row 52: 136+300–136+380, **TCS-3** (≤ 3 m embankment, bypass), 80 m long between TCS-4 and TCS-6 cutting |
| 138+255 | Row 57: 138+200–138+430, **TCS-2** (> 3 m embankment, widening) |

Every other VUP, LVUP and flyover in Schedule B lies inside an approach TCS (TCS-8A/8B/8C/9A/9B/13A/13B).
136+310 is also listed as a cross-junction with a village road (Schedule B p.23).
- **Suggested action:** confirm the structure chainages; if correct, provide RS-wall approach TCS segments (and the corresponding RE-wall quantities).

---

## Checks that PASSED (the system validates, not only criticises)
| Rule | Result |
|---|---|
| SV-TCS-001/002/003 | TCS Schedule PDF: 126 rows, continuous with no gaps or overlaps, all row lengths correct, Σ = 56,230 m = design length 116+670 → 172+900 |
| XD-STR-001 (VUP) | All 7 VUPs (130+250, 131+300, 134+560, 137+585, 147+320, 162+950, 170+800) match between Schedule B §2.9.2 (p.11) and DPR Table 6-10 (p.33): chainage, 1×20 m span, skew |
| XD-PAV-001 | Design traffic 75 MSA is consistent between DPR Main Report and Pavement Design Report |
| AR-BOQ | Sub-estimates 1–6, 9A, 9B, 10–13, 15, 16 match between the DPR and the workbook (within Re 1 rounding) |
| SV-SCH-001 | Schedule A lane-configuration table sums to the stated 56.355 km (existing chainage) |

## Observed but not yet a finding (needs a rule or clarification)
- Schedule A uses **existing chainage** (km 118/745 – 175/100, 56.355 km), while Schedule B/TCS use **design chainage** (116+670 – 172+900, 56.230 km). A chainage equation is needed before comparing locations across these documents (built into the data model).
- The RECAP numbering skips Sub-Estimate 7 (Advisory: confirm intentional).
