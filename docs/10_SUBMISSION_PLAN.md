Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
# 10 · Submission Plan & Scoring Strategy

**Deadline: 07.12.2026, 11:00 AM.** Internal target: submit by **06.12.2026, 10:00 PM**.

## 1. Deliverables checklist

| # | Deliverable (notice) | Artefact | Status |
|---|---|---|---|
| 1 | Concept note: solution, methodology, tech stack, intended application | `submission/01_Concept_Note.pdf` (≤ 6 pages, from README + docs 01/03/04/05) | ☐ |
| 2 | Demo of working PoC: **technical schedule validation + cross-document consistency** | `submission/02_Demo_Video.mp4` (5–7 min) + live demo script | ☐ |
| 3 | Sample outputs: discrepancies with doc/page/table/drawing references and evidence | `submission/03_Observation_Register_NH753B.xlsx` + `.pdf` with evidence crops | ☐ |
| 4 | Technical documentation: architecture, validation logic, performance/accuracy, limitations, future scope | `submission/04_Technical_Documentation.pdf` (docs 01–08 + evaluation report) | ☐ |
| 5 | Source code + technical documentation | `submission/05_Source_Code.zip` / repo link (**no sample data**) | ☐ |
| — | Registration on hackathon.nhai.org | — | ☐ **do first** |

## 2. Scoring strategy (100 marks)

| Criterion | Marks | How MargDrishti-NHAI earns them |
|---|---|---|
| Innovation | 30 | Chainage-indexed knowledge graph; Excel **formula-lineage audit**; vector-CAD band parsing without OCR; **DPR mutation testing** for accuracy; grounded LLM with verifier; R1→R2 revision diffing |
| Feasibility | 30 | Working demo on the **real** sample with real findings (F-01…F-05); on-prem open-source stack; deterministic core; clear pilot plan and costing |
| Scalability & Sustainability | 20 | Rules-as-code codebook updated by NHAI without retraining; containerised; consultant self-check portal; per-rule precision feedback loop |
| Presentation & Documentation | 20 | One-click evidence viewer; severity dashboard; this documentation set; honest limitations |

## 3. Demo script (6 minutes)
1. **Problem (30 s):** thousands of pages, sample-based checks.
2. **Upload** the NH-753B package → live pipeline progress (documents classified, facts extracted, with counts).
3. **Dashboard:** Critical / Major / Minor / Advisory counts; completeness score.
4. **Open F-01** (stale TCS in estimate): split view showing the workbook formula `#N/A` cell ↔ TCS schedule PDF page highlight ↔ chainage strip → suggested action → officer **accepts**.
5. **Open F-05** (LVUP without approach TCS): Schedule B p.12 ↔ TCS p.2 row 52 → officer **edits** severity.
6. **Passed checks:** 126 TCS rows continuous and Σ = 56,230 m; 7 VUPs consistent between Schedule B and DPR. This shows it validates, not only criticises.
7. **Accuracy slide:** mutation-testing recall/precision, extraction F1.
8. **Export** the register (XLSX/PDF) → close with the pilot plan and costing.

## 4. Day-by-day plan

| Date | Focus | Exit check |
|---|---|---|
| Fri 27 Nov (night) | Register; repo + docs (done); team roles | Registered ✔ |
| Sat 28 Nov | P1 + P2: data model, chainage parser, golden-set labelling starts | Schema frozen |
| Sun 29 Nov | P3: TCS, Schedule B, DPR tables extractors | Facts in DB with SourceRefs |
| Mon 30 Nov | P3/P4: estimate workbook (RECAP, formula graph), curve report, KMZ; codebook skeleton | Golden-set F1 measured |
| Tue 1 Dec | P5: SV + XD rules | F-01, F-03, F-05 reproduced |
| Wed 2 Dec | P5: AR rules, clustering, tolerances | F-02, F-04 reproduced |
| Thu 3 Dec | P6 + P7: evidence binder, register, workbench UI | End-to-end demo flow |
| Fri 4 Dec | P7: UI polish, exports; P8: mutation suite | First accuracy numbers |
| Sat 5 Dec | P8: fix failure modes, **code freeze 8 PM** | Recall ≥ 90 % ★ rules |
| Sun 6 Dec | P9: concept note, docs PDF, demo video, clean install test, **submit by 10 PM** | Submitted ✔ |
| Mon 7 Dec | Buffer until 11:00 AM only | — |

## 5. Suggested team roles
| Role | Owns |
|---|---|
| Lead / architect | Data model, validation engine, integration, submission |
| Document-AI engineer | Extractors (PDF, tables, drawings), golden set |
| Data/Excel engineer | Estimate workbook, formula lineage, AR rules, cost reconciliation |
| Frontend engineer | Workbench UI, evidence viewer, exports |
| Highway domain expert (civil) | Rule list, thresholds, severity calibration, triage of findings |
