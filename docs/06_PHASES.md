Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
# 06 · Ten-Phase Delivery Plan

The plan has two horizons:
- **Phases 1–9 = Hackathon PoC**, compressed into **28 Nov → 07 Dec 2026 (submission 11:00 AM)**.
- **Phase 10 = Pilot → Production**, after the hackathon.

Each phase has a **quality gate**. The next phase does not start until the gate passes. This is how the software stays high quality under time pressure.

```mermaid
gantt
  dateFormat YYYY-MM-DD
  title MargDrishti-NHAI – Hackathon timeline (deadline 2026-12-07 11:00)
  section Foundation
  P1 Discovery & requirements lock      :p1, 2026-11-28, 1d
  P2 Data model & chainage referencing  :p2, 2026-11-28, 2d
  section Build
  P3 Ingestion & document intelligence  :p3, 2026-11-29, 3d
  P4 Codebook & rules-as-code           :p4, 2026-11-30, 3d
  P5 Validation engine (SV/XD/AR)       :p5, 2026-12-01, 4d
  P6 Evidence & observation generation  :p6, 2026-12-03, 2d
  P7 Reviewer workbench & reports       :p7, 2026-12-03, 3d
  section Prove & ship
  P8 Evaluation & hardening             :p8, 2026-12-05, 2d
  P9 Packaging & submission             :p9, 2026-12-06, 2d
```

---

### Phase 1 · Discovery & Requirements Lock (Day 1)
**Goal:** know exactly what is being built and how it is scored.
- Register on hackathon.nhai.org **immediately**.
- Requirements traceability matrix (done: [00](00_PROBLEM_ANALYSIS.md)).
- Inventory of sample data and document types (done).
- Talk to 1–2 highway engineers (faculty or practising) and list the **top 25 manual checks** reviewers actually do.
- Freeze MVP scope: ★ rules in [03](03_VALIDATION_ENGINE.md).

**Quality gate:** every notice requirement maps to a component, and the MVP rule list is signed off by the team.

### Phase 2 · Canonical Data Model & Chainage Referencing (Days 1–2)
**Goal:** one schema all extractors write into.
- Pydantic models: Document, SourceRef, Fact, Segment, Structure, Curve, BOQItem, Observation.
- Chainage parser/normaliser (all formats), existing-vs-design basis flag.
- Postgres/SQLite schema + migrations.

**Quality gate:** 100 % unit-test coverage of the chainage parser (≥ 40 cases); Observation JSON schema frozen.

### Phase 3 · Ingestion & Document Intelligence (Days 2–4)
**Goal:** turn the NH-753B package into facts with evidence.
- Extractors: TCS schedule, Schedule A (junctions, culverts, bridges), Schedule B (§2.9 structures, §2.10 TCS table), Schedule D (code references), DPR Main Report tables (6-8…6-11, 10-1), estimate workbook (RECAP, TCS sheet, formula graph, error cells), curve report (HCR/VCR), KMZ.
- Every fact stores a SourceRef (page + bbox / sheet!cell).

**Quality gate:** a hand-labelled **golden set** (≥ 300 fields across the documents) gives field-level F1 ≥ 0.95, and 100 % of facts have a SourceRef.

### Phase 4 · Codebook & Rules-as-Code (Days 3–5)
**Goal:** encode requirements as testable rules.
- Clause registry (IRC:SP:84-2019, IRC:73, IRC:37-2018, IRC:SP:87, Schedule B/D internal requirements).
- Thresholds for geometry (radius, K-value, gradient, clearance) from licensed code copies, cross-verified by the domain expert.
- Rule framework: decorator, applicability, severity, suggested-action templates.

**Quality gate:** every rule has ≥ 1 passing and ≥ 1 failing unit test; every threshold cites a clause and has been reviewed by the domain expert.

### Phase 5 · Validation Engine (Days 4–7), *the mandatory demo focus*
**Goal:** technical schedule validation + cross-document consistency.
- Implement ★ SV, XD, AR rules; DAG runner; root-cause clustering; tolerance profiles; chainage-basis guard.
- Run on NH-753B and triage every finding by hand (true / false positive).

**Quality gate:** reproduces F-01…F-05 from [findings](../findings/PRELIMINARY_FINDINGS.md); manual triage precision ≥ 85 %; runtime ≤ 10 min for the full sample.

### Phase 6 · Evidence Binding & Observation Generation (Days 6–8)
**Goal:** officer-ready observations.
- Evidence binder (page crops with highlights; cell snapshots), re-read verification.
- Template writer + optional local LLM paraphrase with JSON schema + numeric/citation verifier.
- Severity engine with rationale.

**Quality gate:** 0 observations without verified evidence; the verifier blocks 100 % of seeded hallucinations in a red-team test set (≥ 30 cases).

### Phase 7 · Reviewer Workbench & Reports (Days 6–9)
**Goal:** a demo-ready UI an NHAI officer understands in 30 seconds.
- Register grid (filters: severity, discipline, document, chainage) ↔ PDF viewer with highlights ↔ chainage strip.
- Accept / Reject (reason) / Edit; "Machine-generated – for officer review" banner.
- Exports: Observation Register XLSX + PDF.

**Quality gate:** a non-team engineer completes "find the evidence for observation X and accept it" in < 1 minute, with no help.

### Phase 8 · Evaluation, Accuracy & Hardening (Days 8–9)
**Goal:** prove the system works with numbers (Deliverable 4 requires it).
- **DPR mutation testing:** inject ≥ 50 known defects (shifted chainage, changed span, deleted row, altered amount, wrong code edition) into copies of the sample. Measure recall and precision per rule family.
- Extraction F1 on the golden set; runtime and memory profile.
- Fix the top failure modes; freeze the code.

**Quality gate:** evaluation report produced; recall on seeded defects ≥ 90 % for ★ rules; no P0 bugs open.

### Phase 9 · Packaging & Submission (Days 9–10, before 07.12.2026 11:00 AM)
**Goal:** a complete, polished submission.
- Concept note (≤ 6 pages), technical documentation (these docs → PDF), sample outputs (register XLSX/PDF on NH-753B), source code (zip / repo link, **without the sample data**), demo video (5–7 min), slide deck.
- One-command run: `docker compose up` + README.

**Quality gate:** clean-machine install test passes; checklist in [10](10_SUBMISSION_PLAN.md) 100 % ticked; submit **by 6 Dec night**, with 7 Dec morning only as a buffer.

### Phase 10 · Pilot → Production & Scale (post-hackathon, 6–12 months)
| Sub-phase | Duration | Outcome |
|---|---|---|
| 10a Pilot with one NHAI RO / PIU | 3–4 months | 10–15 live DPRs, officer acceptance ≥ 85 %, time saved measured |
| 10b Coverage expansion | 3 months | Full CC rule set (geometry, structures, pavement, drainage, road safety), drawings CV, GAD parsing, BOQ vs SoR rate checks |
| 10c Productionisation | 2–3 months | On-prem/GovCloud K8s, SSO, CERT-In-empanelled security audit, STQC-ready, HA, backup/DR |
| 10d Ecosystem | ongoing | Consultant self-check portal (pre-submission), revision diffing R1→R2→R3, codebook update service for new circulars, analytics across DPRs (common deficiency patterns per consultant) |

**Quality gate (go-live):** pilot KPIs met, security audit closed, officer training done, SOP issued.

---

## Quality engineering practices applied in every phase
- **Definition of Done:** code reviewed, typed (mypy), linted (ruff), unit-tested, golden-set regression green, documented.
- **Golden-set regression in CI:** any drop in extraction F1 or rule precision fails the build.
- **Trunk-based development** with short-lived branches; tagged releases.
- **Fail-safe defaults:** abstain rather than guess; every finding needs human acceptance.
- **Traceability:** requirement → rule → test → observation.
