Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
# 03 · Validation Engine & Rule Catalogue

## 1. How a rule works

```python
@rule(id="SV-TCS-002", family="SV", clauses=["SCHED-B-2.10"],
      severity="MAJOR", applies=lambda p: p.has_doc("TCS_SCHEDULE"))
def tcs_chainage_continuity(p: Project) -> Iterable[Finding]:
    segs = sorted(p.segments(source="TCS_SCHEDULE"), key=lambda s: s.ch_from)
    for a, b in pairwise(segs):
        if b.ch_from != a.ch_to:
            yield Finding(kind="GAP" if b.ch_from > a.ch_to else "OVERLAP",
                          values={"prev_end": a.ch_to, "next_start": b.ch_from},
                          evidence=[a.source, b.source], locations=[(a.ch_to, b.ch_from)])
```

Each rule is **pure, deterministic, unit-tested**, versioned with the codebook, and documents its *false-positive guards* (e.g. "abstain if chainage bases differ").

## 2. Execution order (DAG)

```mermaid
flowchart LR
  SV[SV · Schedule-internal] --> XD[XD · Cross-document]
  XD --> CC[CC · Code compliance]
  XD --> AR[AR · Arithmetic & BOQ]
  CC --> CP[CP · Completeness]
  AR --> CP
```
Later families can suppress or merge earlier ones. For example, a TCS gap explains a missing BOQ quantity, so the result is **one** root-cause observation and not five symptoms.

## 3. Rule catalogue (MVP = ★, hackathon demo scope)

### 3.1 SV · Technical-schedule internal validation
| ID | Check |
|---|---|
| ★ SV-TCS-001 | Row length = ch_to − ch_from (tolerance 0.5 m) |
| ★ SV-TCS-002 | Chainage continuity: no gaps or overlaps between consecutive rows |
| ★ SV-TCS-003 | Coverage: first row = project start, last row = project end; Σ lengths = design length |
| ★ SV-TCS-004 | TCS code used ∈ TCS drawings set; every drawn TCS is used at least once |
| ★ SV-STR-001 | Structure lists: no duplicate chainages within a type; serial numbering continuous |
| SV-SCH-001 | Schedule A lane-config table Σ = stated total length |
| SV-SCH-002 | Schedule D cites the manual matching lane configuration (SP:73 two-lane / SP:84 four-lane / SP:87 six-lane) |

### 3.2 XD · Cross-document consistency (core of Deliverable 2)
| ID | Compare | Attributes |
|---|---|---|
| ★ XD-STR-001 | Schedule B §2.9 structures ↔ DPR Main Report Tables 6-8…6-11 | chainage, span, skew, proposal |
| ★ XD-STR-002 | Structures (VUP/LVUP/SVUP/Flyover) ↔ TCS schedule | structure lies within an approach TCS (8x/9x/13x) |
| ★ XD-TCS-001 | TCS schedule PDF ↔ Schedule B §2.10 table | row-by-row identical |
| ★ XD-TCS-002 | TCS schedule PDF ↔ estimate workbook `TCS Schedule` / `Lane Configuration` sheets | chainage basis, rows, TCS codes |
| ★ XD-EST-001 | Estimate lookup formulas referencing schedule sheets resolve without `#N/A`/`#REF!` | lineage |
| ★ XD-COST-001 | DPR Table 10-1 ↔ estimate RECAP sheet | each sub-estimate, totals, centages |
| XD-STR-003 | Schedule A culverts/bridges (existing) ↔ Schedule B proposals ↔ estimate `Culvert`/`Bridge` sheets | count and chainage reconciliation |
| XD-JN-001 | Schedule A junction list ↔ Schedule B §3 junction improvement ↔ `Summ-Junction` | |
| XD-GEO-001 | Curve report HCR ↔ KMZ alignment ↔ plan & profile sheet chainages | start/end, length |
| XD-PAV-001 | Design MSA: Traffic report ↔ Pavement report ↔ DPR §6.4 ↔ Schedule B §5 | value, design period |
| XD-PPT-001 | PATSC PPT key figures ↔ DPR | length, cost, structure counts |

### 3.3 CC · Code compliance (examples; thresholds come from the licensed codebook)
| ID | Check | Reference |
|---|---|---|
| CC-GEO-001 | Horizontal radius ≥ minimum for design speed and terrain | IRC:SP:84-2019 §2 / IRC:73 |
| CC-GEO-002 | Transition length ≥ required minimum | IRC:SP:84 / IRC:38 |
| CC-GEO-003 | Vertical curve K-value (crest/sag) ≥ minimum for design speed and sight distance | IRC:SP:84 / IRC:SP:23 |
| CC-GEO-004 | Gradient ≤ ruling/limiting gradient for terrain | IRC:SP:84 |
| CC-GEO-005 | Superelevation ≤ e_max (7 % plain/rolling) | IRC:SP:84 / IRC:38 |
| CC-XS-001 | Median width, paved/earthen shoulder widths vs Schedule B and manual | IRC:SP:84 §2 |
| CC-STR-001 | Vertical clearance at VUP ≥ 5.5 m, LVUP ≥ 4.0 m, SVUP ≥ 3.5 m | IRC:SP:84 §2.10 |
| CC-PAV-001 | Pavement design period & method consistent with stated MSA | IRC:37-2018, IRC:SP:59 |
| CC-REF-001 | Superseded code editions cited (e.g. old IRC edition where a newer one is mandated) | Codebook effective dates |
| CC-CIRC-001 | Applicable MoRTH/NHAI circulars (e.g. ≤ 6 months before bid due date, per Schedule D §2(c)) | Circular registry |

### 3.4 AR · Arithmetic & BOQ
| ID | Check |
|---|---|
| ★ AR-XLS-001 | Formula error cells (`#REF!`, `#N/A`, `#DIV/0!`, `#VALUE!`) contributing to any total |
| AR-XLS-002 | Hard-coded numbers overriding formulas in otherwise formula-driven columns |
| AR-BOQ-001 | Qty × Rate = Amount; Σ items = sub-estimate; Σ sub-estimates = RECAP |
| AR-BOQ-002 | Duplicate items (same description and chainage range in two sub-estimates) |
| AR-BOQ-003 | Quantity plausibility: e.g. MCW area ≈ length × width from TCS (±tolerance) |
| AR-CEN-001 | Centages (GST 18 %, contingency, escalation, IDC) recomputed from base |

### 3.5 CP · Completeness
| ID | Check |
|---|---|
| CP-DOC-001 | Mandatory DPR volumes present (per NHAI DPR checklist / ToR) |
| CP-SEC-001 | Mandatory chapters present in Main Report (traffic, pavement, structures, EIA, SIA, LA, utilities, cost, economics) |
| CP-ANX-001 | Every Annex/Appendix referenced in text exists (e.g. "Appendix A-I index map") |
| CP-DRW-001 | Plan & profile sheets cover the full chainage without gaps |
| CP-STR-001 | Every structure in Schedule B has a GAD or a typical drawing reference |

## 4. Severity model

| Severity | Definition | Examples |
|---|---|---|
| **Critical** | Affects approval: wrong or unreliable cost/quantity basis, safety-critical code violation, missing mandatory document | Estimate built on stale TCS; VUP clearance below code |
| **Major** | Material inconsistency between documents or code deviation that needs correction before approval | Structure in Schedule B absent from DPR table; wrong manual cited |
| **Minor** | Local inconsistency with limited impact | Rounding differences in sub-estimates; serial-number gaps |
| **Advisory** | Good practice, clarification, presentation | Template leftovers; unclear units |

Severity = `rule.default` adjusted by **impact modifiers**: affects cost total (+1), safety-related (+1), single-row vs systemic (systemic +1), explained elsewhere in the DPR (−1). It is capped at Critical, and the rationale is printed in the observation.

## 5. Avoiding false positives
- Chainage-basis guard (existing vs design).
- Tolerance profiles per attribute (length ±0.5 m, money ±Rs 1 rounding, %).
- "Explained-by" search: before emitting, look for text in the DPR that explicitly explains the deviation (e.g. "Retained section"). If found, attach it and downgrade.
- Root-cause clustering, so one cause gives one observation.
- Per-rule precision tracked from officer feedback. Rules under 70 % precision automatically move to *Advisory* until they are fixed.
