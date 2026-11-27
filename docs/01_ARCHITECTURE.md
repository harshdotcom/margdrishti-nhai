Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
# 01 · System Architecture

## 1. Design principles

1. **Evidence-first.** No observation exists without machine-verifiable evidence pointers (document, page, bounding box / table cell, extracted value).
2. **Deterministic core, AI at the edges.** Numbers, chainages and arithmetic are checked by **deterministic code**. AI (ML/LLM/CV) is used where the input is unstructured: layout understanding, table recovery, entity normalisation, and wording of observations. It is **never** the judge of a numeric fact.
3. **Chainage is the universal join key.** Every fact in a highway DPR is located along the alignment, so all extracted facts are linearly referenced (chainage from–to). That lets the system compare Schedule A ↔ Schedule B ↔ TCS ↔ drawings ↔ BOQ.
4. **Rules as code, codes as data.** IRC/MoRTH/NHAI requirements are stored as versioned, testable rules with clause citations. When a circular changes, a rule changes, with no retraining.
5. **Human-in-the-loop by construction.** Each finding has the status `PENDING_OFFICER_REVIEW` until a named officer acts on it, and every action is audit-logged.
6. **Offline-capable and sovereign.** Runs fully on-premise with open-weight models. No DPR data leaves NHAI infrastructure.

## 2. Context view (C4 level 1)

```mermaid
flowchart TB
  Consultant[DPR Consultant] -- submits DPR package --> MD
  Officer[NHAI Domain / Principal Expert] -- reviews, accepts/rejects --> MD
  PATSC[Appraisal Committee] -- consumes register --> MD
  Admin[Codebook Admin<br/>NHAI Tech Division] -- maintains rules & circulars --> MD
  MD[MargDrishti-NHAI<br/>DPR Appraisal Assistant]
  MD -- optional --> DMS[NHAI document / project systems]
```

## 3. Container view (C4 level 2)

```mermaid
flowchart LR
  subgraph Client
    UI[Reviewer Workbench<br/>React + PDF.js]
  end
  subgraph API
    GW[FastAPI Gateway<br/>AuthN/Z, REST]
  end
  subgraph Workers[Async Workers]
    ING[Ingestion<br/>workers]
    EXT[Extraction<br/>workers]
    VAL[Validation<br/>engine]
    OBS[Observation<br/>writer]
  end
  subgraph AI[AI Services - on-prem]
    LLM[LLM server<br/>vLLM / Ollama]
    LAY[Layout & table models<br/>Docling / Table Transformer]
    OCR[OCR fallback<br/>PaddleOCR / Tesseract]
    EMB[Embedding model]
  end
  subgraph Data
    OBJ[(Object store<br/>MinIO: raw files, page images)]
    PG[(PostgreSQL + PostGIS + pgvector<br/>project graph, rules, observations, audit)]
    Q[(Redis<br/>job queue)]
  end
  UI --> GW --> Q
  Q --> ING --> OBJ
  ING --> EXT --> PG
  EXT --> LAY & OCR & LLM
  VAL --> PG
  OBS --> LLM
  OBS --> PG
  GW --> PG
  EMB --> PG
```

## 4. Components

### 4.1 Ingestion & Document Intelligence
| Input | Technique | Output |
|---|---|---|
| Word/Excel→PDF (reports, schedules) | Text layer with word coordinates (pdfplumber / pypdfium2); layout & table structure (Docling); heading hierarchy → section tree | `Section`, `Table`, `Paragraph` nodes with page + bbox |
| CAD vector PDF (TCS, plan & profile, furniture, GAD) | Word-level coordinates → **geometric band parser** (chainage axis, FRL/EGL rows, title block); CV only for symbols | `ProfilePoint(ch, FRL, EGL)`, `DrawingSheet(ch_from, ch_to, title)` |
| Excel (estimate, curve reports) | openpyxl for values **and** formulas; formula dependency graph; sheet-role classifier (Abs / Mes / RECAP / lookup) | `BOQItem`, `CostLine`, `FormulaEdge`, `HorizontalCurve`, `VerticalCurve` |
| KMZ / KML | Parse geometry → reproject (WGS-84 ↔ UTM 43N) → linear referencing | `Alignment` LineString, chainage calibration |
| PPTX | python-pptx text + tables | `Slide` facts (for PATSC-vs-DPR consistency) |
| Scanned pages (if any) | OCR fallback with confidence | Same nodes, flagged `ocr=true` |

**Every extracted fact** stores a `SourceRef {doc_id, page, bbox | sheet!cell, table_id, row, col, extractor, confidence}`.

### 4.2 Normaliser & Project Knowledge Graph
- Units (m, km, mm, %, Rs, lakh/crore), chainage formats (`116+670`, `116/670`, `116.670 km`, `116670`), structure-type synonyms (VUP / Vehicular Underpass), TCS codes.
- Entity resolution: "Major Bridge 133+100" in Schedule B = "MJB @ 133.100" in the estimate = GAD sheet title.
- Stored as relational tables plus a `fact` table (subject, predicate, value, unit, ch_from, ch_to, source_ref) so the system can **compare the same predicate from multiple sources**.

### 4.3 Codebook (Knowledge Base)
- Clause registry: `IRC:SP:84-2019 §2.x`, `IRC:73`, `IRC:37-2018`, `IRC:SP:87`, `MoRTH Specifications (5th Rev.)`, NHAI/MoRTH circulars, with effective dates.
- Each rule is a **Python/YAML rule** with: id, clause citation, applicability predicate (terrain, design speed, lane config, mode HAM/EPC/BOT), check function, severity default, suggested-action template, unit tests.
- Clause text is stored as **short paraphrase + reference**, since IRC codes are copyrighted. Full text is loaded only where NHAI provides a licensed copy.

### 4.4 Validation Engine
Runs rule families in a DAG (see [03](03_VALIDATION_ENGINE.md)):
`SV` schedule-internal → `XD` cross-document → `CC` code compliance → `AR` arithmetic & BOQ → `CP` completeness.
Rules are pure functions `(project_graph, codebook) -> [Finding]`, so they are parallel and reproducible.

### 4.5 Evidence Binder & Observation Writer
1. Binder: resolves each `SourceRef` to a page crop (image + highlighted bbox) and **re-reads** the value from the source to confirm it (anti-hallucination check #1).
2. Writer: fills a **fixed template**. An LLM may polish the wording only within a constrained JSON schema. A post-check verifies that every number and chainage in the text exists in the evidence (check #2).
3. Dedup and clustering: 40 rows failing the same rule become **one** observation with a list of locations.

### 4.6 Reviewer Workbench
- Observation list (filter by severity, discipline, document, chainage range) ↔ split-screen **source viewer** with highlights ↔ chainage strip map (Leaflet + alignment).
- Actions: Accept / Reject (reason code) / Edit / Merge / Add manual observation.
- Every finding carries a visible banner *"Machine-generated – for officer review"* until accepted.
- Export: NHAI-style observation register (XLSX, PDF, DOCX), plus JSON for systems.

### 4.7 Feedback & Learning loop
Rejections with reason codes (`false positive`, `wrong evidence`, `not applicable`, `already addressed`) feed rule tuning and extraction-model fine-tuning. Per-rule precision is tracked on a dashboard.

## 5. Processing pipeline (sequence)

```mermaid
sequenceDiagram
  participant U as Officer
  participant API
  participant I as Ingestion
  participant X as Extraction
  participant V as Validation
  participant O as Observation Writer
  U->>API: Upload DPR package (zip)
  API->>I: job(project_id)
  I->>I: unzip, hash, classify each file (report/schedule/TCS/P&P/estimate/KMZ)
  I->>X: per-file extraction tasks (parallel)
  X->>X: text+coords, tables, formulas, geometry → facts with SourceRef
  X->>V: project graph ready
  V->>V: SV → XD → CC → AR → CP rules
  V->>O: raw findings
  O->>O: bind evidence, verify values, cluster, severity, wording
  O->>API: Observation Register (PENDING_OFFICER_REVIEW)
  U->>API: accept / reject / edit
  API->>V: feedback (per-rule precision)
```

## 6. Deployment views

| Stage | Topology |
|---|---|
| **Hackathon PoC** | Single laptop / workstation: Docker Compose (api, worker, postgres, minio, ollama). CPU-only works; GPU optional for LLM. |
| **Pilot (one RO / PIU)** | 1 on-prem GPU server (2× 48 GB GPU) + 1 app server, or a MeitY-empanelled GovCloud VPC. Docker Compose → k3s. |
| **Production (NHAI-wide)** | Kubernetes in NHAI DC / GovCloud, horizontal workers, GPU node pool, HA PostgreSQL, SSO (NHAI AD / Keycloak), central codebook service. |

## 7. Non-functional targets

| Attribute | Target |
|---|---|
| Throughput | 5,000-page DPR fully processed in **≤ 2 h** on pilot hardware; schedule + cross-doc checks in ≤ 10 min |
| Extraction accuracy | Field-level F1 ≥ 0.95 on schedules/TCS/estimates; ≥ 0.90 on drawings |
| Observation precision | ≥ 85 % officer acceptance (pilot), with per-rule tracking |
| Traceability | 100 % of observations carry ≥ 1 verified SourceRef |
| Reproducibility | Same input + same codebook version ⇒ identical register (rules deterministic; LLM temp 0, pinned model hash) |
| Availability | 99.5 % (pilot), 99.9 % (production) |
| Security | On-prem, role-based access, encrypted at rest (AES-256) and in transit (TLS 1.2+), full audit log |
