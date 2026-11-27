Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
# 00 · Problem Analysis & Requirements Traceability

## 1. Problem in one paragraph
NHAI reviews DPRs mostly by hand. Because a submission is so large, review is **sample-based**. Quality depends on the individual officer. Code compliance (IRC, MoRTH, NHAI/Ministry circulars) is checked manually against references that keep changing. Quantities and costs are checked arithmetically **only on samples**, so errors, duplicates and inconsistencies surface **at execution stage**, when they are most expensive to fix.

## 2. Requirements traceability matrix (Notice → MargDrishti-NHAI)

| ID | Source in notice | Requirement | MargDrishti-NHAI component | Doc |
|---|---|---|---|---|
| R1 | Area (i) | Extract information from reports, schedules, tables, drawings, GADs, BOQs, estimates | Ingestion & Document Intelligence | 01 §3.1, 04 |
| R2 | Area (ii) | Verify design parameters incl. geometric design against IRC/MoRTH | Code-Compliance rules (CC-*) + Codebook | 03 §3.3 |
| R3 | Area (iii) | Cross-check technical schedules vs reports, design chapters, drawings: chainages, structures, dimensions | Schedule & Cross-Document rules (SV-*, XD-*) | 03 §3.1–3.2 |
| R4 | Area (iv) | Find missing information, discrepancies across documents, schedules, drawings, estimates | Completeness (CP-*) + Arithmetic (AR-*) rules | 03 §3.4–3.5 |
| R5 | Area (v) | Structured observations: deficiency, evidence, source reference, requirement | Evidence Binder + Observation Writer | 02 §4, 04 §5 |
| R6 | Expected char. 1 | Link every observation to doc/chapter/page/table/drawing, extracted value, code clause, suggested action | Observation schema (mandatory fields) | 02 §4 |
| R7 | Expected char. 2 | Severity: Critical / Major / Minor / Advisory | Severity model | 03 §4 |
| R8 | Expected char. 3 | No unsupported assertions | Grounding guardrails, citation verifier | 04 §5 |
| R9 | Expected char. 4 | Assist, not replace; machine findings marked for officer review | Reviewer Workbench, status workflow | 01 §3.6 |
| D1 | Deliverable 1 | Concept note | `submission/Concept_Note.pdf` | 10 |
| D2 | Deliverable 2 | **Demo: technical schedule validation + cross-document consistency** (mandatory focus) | Phases 3–7 MVP | 06, 10 |
| D3 | Deliverable 3 | Sample outputs with references and evidence | Observation Register on NH-753B | findings/ |
| D4 | Deliverable 4 | Architecture, validation logic, **performance/accuracy assessment**, limitations, future scope | docs/ + evaluation report | 07 |
| D5 | Deliverable 5 | Source code + technical documentation | `prototype/` | — |

## 3. Sample data inventory (NH-753B, as downloaded)

Project: *Upgradation of existing 2-lane to 4-lane, GJ/MH Border–Sagbara–Dediapada–Netrang section of NH-753B, Design Ch. 116+670 to 172+900, Hybrid Annuity Mode, Gujarat*. Consultant: Geo Designs & Research (P) Ltd. with Sai Geotechnical Lab India. Draft DPR dated August 2026.

| Folder | File | Type | Pages / size | Text layer | Notes |
|---|---|---|---|---|---|
| Reports | NH 753B Draft DPR (Main Report)-R1.pdf | Word→PDF | 77 p | Yes | 15 chapters + annexures; cost Table 10-1 on p.51–52 |
| Reports | NH 753B Traffic Survey Report.pdf | Merged PDF | 158 p | Yes | ATCC, axle load, growth, MSA |
| Reports | NH 753B - Pavement Design Report.pdf | Merged PDF | 133 p | Yes | 75 MSA design traffic, IRC:37 / SP:59 |
| Technical Schedules | Schedule A (NH-753B).pdf | Word→PDF | 19 p | Yes | Site, ROW, junctions, bridges, culverts |
| Technical Schedules | Schedule B (NH-753B).pdf | Word→PDF | 61 p | Yes | Development: widths, geometry, structures, TCS table, pavement, drainage |
| Technical Schedules | Schedule C (NH-753B).pdf | Word→PDF | 24 p | Yes | Project facilities |
| Technical Schedules | Schedule D (NH-753B).pdf | Word→PDF | 12 p | Yes | Specifications & standards |
| Typical Cross Sections | TCS Schedule NH-753B (02-09-2026).pdf | Excel→PDF | 5 p | Yes | 126 rows, 116+670 → 172+900 |
| Typical Cross Sections | NH 753B TCS -02-09-2026.pdf | AutoCAD LT | 20 p (A3) | Yes (vector) | TCS drawings |
| Plan & Profile | NH 753B - Plan & Profile.pdf | Civil 3D | 83 p (A3), 373 MB | Yes (vector) | FRL, EGL, chainage bands |
| Plan & Profile | Netrang Road Furniture Drawing.pdf | Civil 3D | 58 p (A3), 294 MB | Yes (vector) | Signs, markings, furniture |
| Plan & Profile | Curve Reports NH-753B.xlsx | Excel | 10 sheets | n/a | HCR, VCR, K-values, e%, widening |
| Plan & Profile | NH-753B Alignment R11.kmz | KML | 3.5 MB | n/a | Alignment geometry (WGS-84); HCR is in UTM (≈ EPSG:32643) |
| PATSC Documents | Cost Estimate - Road works (R4) (15.09.2026).xlsx | Excel | 73 sheets | n/a | RECAP (HAM/EPC), Abs/Mes per item, TCS sheet, structures |
| PATSC Documents | PATSC PPT (NH-753B) Netrang-Sagbara (R02).pptx | PowerPoint | 7 MB | n/a | Appraisal presentation |

**Key observation for design:** every PDF in the sample has a **text layer**, including the CAD drawings, which are vector plots with real text. So:
1. OCR is a **fallback**, not the primary path. Precision is higher and compute cost lower.
2. Drawing text comes with **x/y coordinates**, so plan & profile bands (FRL, EGL, chainage) can be rebuilt geometrically.
3. Excel workbooks keep **formulas**, so we can audit how each quantity is derived (cost lineage), not just the final numbers.

## 4. Who uses it, and how

| Persona | Need | How MargDrishti-NHAI serves them |
|---|---|---|
| Domain Expert (highways / structures / pavement) | Find substantive design deficiencies fast | Filtered register by discipline; evidence side-by-side |
| Principal Expert / PD | Overall completeness, approval-blocking items | Dashboard: Critical / Major counts, completeness score |
| Appraisal Committee (PATSC) | Defensible, consistent observations | Exportable register with clause citations |
| DPR Consultant (future) | Pre-submission self-check | Same engine run before submission, which cuts down revision cycles |
