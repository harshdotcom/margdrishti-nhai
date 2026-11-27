Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
# 02 · Data Model

## 1. Chainage linear referencing

All location-bearing facts are stored with `ch_from` and `ch_to` in **metres** (`116+670` → `116670.0`). Point features have `ch_from = ch_to`.

Two chainage systems exist in a DPR and must **never be silently mixed**:

| System | Example in NH-753B | Field |
|---|---|---|
| Existing chainage | km 118/745 to 175/100 (Schedule A, 56.355 km) | `ch_basis = 'EXISTING'` |
| Design chainage | 116+670 to 172+900 (Schedules B, TCS, P&P, 56.230 km) | `ch_basis = 'DESIGN'` |

A `ChainageEquation` table maps one to the other where the DPR provides correlation, using the alignment KMZ and HCR to calibrate. Any rule comparing facts with different bases must convert or abstain. *(This alone prevents a whole class of false positives.)*

## 2. Core entities

```mermaid
erDiagram
  PROJECT ||--o{ DOCUMENT : has
  DOCUMENT ||--o{ PAGE : has
  PAGE ||--o{ BLOCK : "text/table/figure"
  DOCUMENT ||--o{ SHEET : "xlsx sheets"
  PROJECT ||--o{ FACT : has
  FACT }o--|| SOURCE_REF : "evidenced by"
  PROJECT ||--o{ SEGMENT : "TCS / lane config"
  PROJECT ||--o{ STRUCTURE : "bridges, VUP, culverts"
  PROJECT ||--o{ JUNCTION : has
  PROJECT ||--o{ CURVE : "H & V curves"
  PROJECT ||--o{ BOQ_ITEM : has
  BOQ_ITEM ||--o{ FORMULA_EDGE : "derives from"
  RULE ||--o{ FINDING : produces
  FINDING }o--o{ SOURCE_REF : cites
  FINDING }o--|| OBSERVATION : "clustered into"
  OBSERVATION ||--o{ REVIEW_ACTION : "officer actions"
  RULE }o--|| CLAUSE : implements
```

| Entity | Key attributes |
|---|---|
| `Document` | id, project_id, filename, sha256, doc_type (MAIN_REPORT, SCHEDULE_A..D, TCS_SCHEDULE, TCS_DRAWING, PLAN_PROFILE, ESTIMATE, CURVE_REPORT, ALIGNMENT, PPT, TRAFFIC, PAVEMENT), revision, date |
| `SourceRef` | doc_id, page, bbox [x0,y0,x1,y1] **or** sheet + cell, table_id, row, col, raw_text, extractor, confidence |
| `Fact` | subject (entity id), predicate (e.g. `span_arrangement`), value, unit, ch_from, ch_to, ch_basis, source_ref_id |
| `Segment` | ch_from, ch_to, tcs_code, description, lane_config, terrain, source |
| `Structure` | type (MJB, MNB, VUP, LVUP, SVUP, PUP, FLYOVER, ROB, BOX, PIPE), chainage, span_arrangement, skew, width, vertical_clearance, proposal (new/widening/reconstruction), source |
| `Curve` | kind (H/V), ch_start, ch_end, radius / K, transition length, design speed, superelevation |
| `BOQItem` | sub_estimate, item_no, description, unit, qty, rate, amount, sheet!cell, formula |
| `FormulaEdge` | from_cell → to_cell (lineage graph) |
| `Clause` | code (IRC:SP:84-2019), clause no., version, effective_from, short_paraphrase |
| `Rule` | id, family, clause_ids, applicability, severity_default, version |

## 3. Example facts (NH-753B)

```json
{"subject":"STRUCT:VUP@130250","predicate":"span_arrangement","value":"1x20","unit":"m",
 "ch_from":130250,"ch_to":130250,"ch_basis":"DESIGN",
 "source":{"doc":"Schedule B (NH-753B).pdf","page":11,"table":"2.9.2","row":1}}

{"subject":"STRUCT:VUP@130250","predicate":"span_arrangement","value":"1x20","unit":"m",
 "source":{"doc":"NH 753B Draft DPR (Main Report)-R1.pdf","page":33,"table":"Table 6-10","row":1}}
```
Two sources with the same subject and predicate, and **equal values**, give an XD rule a PASS. If the values differ, the result is a FINDING.

## 4. Observation schema (output contract)

```json
{
  "observation_id": "NH753B-OBS-0007",
  "project_id": "NH753B-SAGBARA-NETRANG",
  "rule_id": "XD-EST-001",
  "title": "Cost-estimate lookups reference a TCS sheet on a different chainage basis",
  "discipline": "Cost & Quantities",
  "severity": "CRITICAL",
  "severity_rationale": "Quantity derivation for retaining wall, crash barrier and structure sheets depends on it; affects estimate approval",
  "description": "…template-generated, evidence-bounded text…",
  "evidence": [
    {"doc": "Cost Estimate - Road works (R4) (15.09.2026).xlsx", "sheet": "TCS Schedule", "range": "B7:C59",
     "extracted_value": "136100 → 170823 (53 rows)"},
    {"doc": "TCS Schedule NH-753B (02-09-2026).pdf", "page": 1, "table": "TCS Schedule",
     "extracted_value": "116+670 → 172+900 (126 rows)"},
    {"doc": "Cost Estimate - Road works (R4) (15.09.2026).xlsx", "sheet": "Ch. Retaining wall", "cell": "H33",
     "formula": "=+INDEX('TCS Schedule'!$E$6:$E$60, MATCH(B33, 'TCS Schedule'!$C$6:$C$60, 1)+1)",
     "extracted_value": "#N/A"}
  ],
  "requirement": {"type": "INTERNAL_CONSISTENCY", "ref": "Schedule B §2.10 TCS table / approved TCS Schedule dt 02-09-2026"},
  "suggested_action": "Replace the 'TCS Schedule' sheet with the approved TCS schedule (02-09-2026), re-run dependent lookups, and re-confirm quantities in affected Abs/Mes sheets.",
  "locations": [{"ch_from": 116670, "ch_to": 172900}],
  "confidence": 0.97,
  "generated_by": {"engine": "MargDrishti-NHAI 0.1.0", "codebook": "2026.11", "llm": null},
  "status": "PENDING_OFFICER_REVIEW",
  "review": null
}
```

**Mandatory fields** (an observation is not emitted unless they are all filled): `rule_id`, `severity`, `evidence[≥1 verified]`, `extracted_value` per evidence, `requirement`, `suggested_action`, `status`.

## 5. Status workflow

```mermaid
stateDiagram-v2
  [*] --> PENDING_OFFICER_REVIEW
  PENDING_OFFICER_REVIEW --> ACCEPTED
  PENDING_OFFICER_REVIEW --> ACCEPTED_WITH_EDIT
  PENDING_OFFICER_REVIEW --> REJECTED: reason code
  ACCEPTED --> ISSUED_TO_CONSULTANT
  ACCEPTED_WITH_EDIT --> ISSUED_TO_CONSULTANT
  ISSUED_TO_CONSULTANT --> RESOLVED: next DPR revision re-check passes
  ISSUED_TO_CONSULTANT --> OPEN_CARRIED_FORWARD
```

Re-running the engine on revision R2 automatically **diffs** against R1. Resolved items close themselves, with evidence. New items are flagged as *introduced in R2*.
