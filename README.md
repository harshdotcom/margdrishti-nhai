Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
# MargDrishti-NHAI (मार्गदृष्टि)
### Evidence-first AI for Detailed Project Report (DPR) appraisal of National Highway projects

> **Marg** (road) + **Drishti** (vision / insight): an AI assistant for appraising NHAI Detailed Project Reports.
> Built for **NHAI Innovation Hackathon 8.0**. Problem statement: *AI-enabled automation of DPR review and validation.*
> Final submission: **07.12.2026, 11:00 AM**

---

## 1. What MargDrishti-NHAI does

An NHAI DPR runs to several thousand pages: reports, technical schedules (A, B, C, D), Typical Cross Sections (TCS), plan & profile drawings, BOQs, cost-estimate workbooks, survey data and alignment files. Today an officer checks it **by hand and on a sample basis**.

MargDrishti-NHAI reads **every** document in a DPR submission. It turns them into a single **chainage-indexed project model**, then runs hundreds of deterministic and AI-assisted checks. The output is an **Observation Register**. Every finding in it has:

| Field | Example |
|---|---|
| Observation | LVUP at Ch. 136+310 (Schedule B §2.9.3) lies in a TCS-3 normal-embankment segment, with no underpass-approach TCS |
| Evidence | `Schedule B (NH-753B).pdf` p.12 · `TCS Schedule NH-753B (02-09-2026).pdf` p.2, row 52 |
| Extracted values | Structure = LVUP @ 136+310; TCS row 52 = 136+300–136+380, TCS-3 |
| Requirement relied on | Schedule B §2.9 / §2.10 must be mutually consistent (approach TCS at grade-separated structures) |
| Severity | **Major** |
| Suggested compliance action | Revise the TCS schedule to show an RS-wall approach (TCS-8x/9x), or correct the LVUP chainage |
| Status | `MACHINE-GENERATED, PENDING OFFICER REVIEW` |

**What MargDrishti-NHAI is not:** it is not a chatbot over PDFs. It **assists** Principal and Domain Experts and Appraisal Committees and never replaces them. Every machine finding stays marked *for officer review* until a human accepts it.

## 2. Proof that the approach works on the real sample DPR

A first exploratory pass over the hackathon sample (NH-753B, GJ/MH Border–Sagbara–Dediapada–Netrang, Design Ch. 116+670 to 172+900, 56.230 km, HAM) already found real, citable discrepancies:

| # | Finding | Severity (proposed) |
|---|---|---|
| F-01 | **195 lookup formulas** in the cost-estimate workbook (`Ch. Retaining wall`, `Crash Barrier Qty`, `Minor Bridge`, `Grade Seperator`, `Railway Structures`) point to a **`TCS Schedule` sheet that uses a different chainage basis** (136+100 → 170+823, 53 rows, "Six lane VUP", "Retained"). The approved TCS schedule (02-09-2026) runs 116+670 → 172+900 in 126 rows. The lookups return `#N/A`. | Critical |
| F-02 | Total Project Cost in DPR Table 10-1 (**Rs 12,52,68,32,365**) ≠ RECAP (HAM) in the estimate workbook (**Rs 12,52,58,10,373**). The difference of about **Rs 10.22 lakh** comes from Sub-Estimates 8, 14 and 17. | Major |
| F-03 | Schedule D clause 2(a) cites **IRC:SP:73-2018 (Two-Laning manual)**, but this is a **four-laning** project and Annex-I correctly cites IRC:SP:84-2019. | Major |
| F-04 | **1,321 formula-error cells** (`#REF!`, `#N/A`, `#DIV/0!`) across the cost-estimate workbook, including 84 `#REF!` in the `Normative` sheet | Major |
| F-05 | 2 LVUPs (136+310, 138+255) fall in normal TCS-3/TCS-2 segments, with no underpass-approach TCS | Major |

Details, evidence and the checks that **passed** are in [`findings/PRELIMINARY_FINDINGS.md`](findings/PRELIMINARY_FINDINGS.md).

## 3. Architecture at a glance

```mermaid
flowchart LR
  A[DPR Package<br/>PDF · XLSX · KMZ · PPTX · DWG-PDF] --> B[Ingestion &<br/>Document Intelligence]
  B --> C[(Chainage-indexed<br/>Project Knowledge Graph<br/>PostgreSQL + PostGIS)]
  K[(Codebook<br/>IRC · MoRTH · NHAI circulars<br/>rules-as-code, versioned)] --> D
  C --> D[Validation Engine<br/>schedule · cross-doc · code · arithmetic · completeness]
  D --> E[Evidence Binder &<br/>Grounded Observation Writer]
  E --> F[Reviewer Workbench<br/>accept · reject · edit]
  F --> G[Observation Register<br/>XLSX · PDF · JSON]
  F -->|feedback| D
```

Full details are in [`docs/01_ARCHITECTURE.md`](docs/01_ARCHITECTURE.md).

## 4. Documentation map

| Doc | Contents |
|---|---|
| [00 Problem Analysis](docs/00_PROBLEM_ANALYSIS.md) | Notice requirements → traceability matrix; sample-data inventory |
| [01 Architecture](docs/01_ARCHITECTURE.md) | System architecture, components, data flow, deployment views |
| [02 Data Model](docs/02_DATA_MODEL.md) | Canonical DPR model, chainage referencing, Observation schema |
| [03 Validation Engine](docs/03_VALIDATION_ENGINE.md) | Rule catalogue, validation logic, severity model |
| [04 AI / ML Pipeline](docs/04_AI_ML_PIPELINE.md) | Extraction, LLM usage, grounding and anti-hallucination controls |
| [05 Tech Stack](docs/05_TECH_STACK.md) | Technology choices, licences, reasons |
| [06 Ten-Phase Plan](docs/06_PHASES.md) | 10 phases from hackathon PoC to production, with quality gates |
| [07 Quality & Evaluation](docs/07_QUALITY_AND_EVALUATION.md) | Accuracy metrics, golden set, DPR mutation testing |
| [08 Security & Deployment](docs/08_SECURITY_AND_DEPLOYMENT.md) | Data confidentiality, on-prem / GovCloud, audit trail |
| [09 Costing](docs/09_COSTING.md) | Hackathon, pilot and production cost; ROI model |
| [10 Submission Plan](docs/10_SUBMISSION_PLAN.md) | Deliverable mapping, scoring strategy, day-by-day plan to 07.12.2026 |

## 5. Repository layout

```
margdrishti-nhai/
├── README.md
├── docs/                      # architecture & design documentation
├── findings/                  # sample observation outputs on NH-753B
├── prototype/
│   ├── margdrishti_nhai/      # application source (built in Phases 2–7)
│   └── spikes/                # exploratory scripts used to produce early findings
└── data/raw/                  # hackathon sample DPR (NOT committed, see .gitignore)
```

## 6. Quick start (exploratory spike)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install openpyxl
sudo apt install poppler-utils            # pdftotext / pdfinfo
python prototype/spikes/nh753b_spike.py   # reproduces F-01…F-05 and the TCS continuity check (~5 s)
```

## 7. Data confidentiality

The NHAI sample DPR material is provided **solely for this hackathon**. It must not be shared, published or used for any other purpose (Hackathon notice, Terms & Notes). `data/` is git-ignored. No sample data is sent to any external service unless the team explicitly decides to do so for the hackathon purpose. The default pipeline runs **fully offline**. See [08 Security](docs/08_SECURITY_AND_DEPLOYMENT.md).
