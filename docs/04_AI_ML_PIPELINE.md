Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
# 04 · AI / ML Pipeline

## 1. Where AI is used (and where it is not)

| Task | Approach | Why |
|---|---|---|
| Document type classification | Rules on filename/title block + small classifier (embeddings + logistic regression) | Cheap and robust |
| Layout & reading order, headings | Docling (layout model) on text-layer PDFs | Recovers section tree and tables from Word/Excel exports |
| Table structure recovery | Docling TableFormer / Table Transformer; fallback: coordinate clustering | Schedules are table-heavy; wrapped cells ("Cross\nJunction") need structure models |
| Drawing text understanding | **Geometric parsing** of vector text (no OCR) + CV symbol detection (YOLO-class model, Phase 10) | CAD PDFs carry exact text and positions |
| Entity normalisation (synonyms, structure names) | Dictionary + embeddings; LLM as last resort with constrained output | Deterministic first |
| Requirement retrieval (which clause applies) | Hybrid search (BM25 + pgvector) over the codebook; rule applicability predicates | Explainable |
| Observation wording | Template + LLM paraphrase under a JSON schema, then numeric/citation verification | Readable, grounded |
| Officer Q&A (optional) | RAG over the project graph with mandatory citations | Secondary feature, not the core |
| **Numeric comparison, arithmetic, chainage logic** | **Deterministic code only** | Must be exact and reproducible |

## 2. Extraction pipeline per document

```mermaid
flowchart LR
  F[File] --> T{Type?}
  T -- PDF text layer --> P1[pdfplumber words + coords]
  T -- PDF no text --> O[OCR fallback]
  P1 --> L[Docling layout + tables]
  O --> L
  L --> S[Section tree + tables]
  S --> E[Schema mappers<br/>per doc type]
  T -- XLSX --> X[openpyxl values + formulas<br/>→ formula graph]
  X --> E
  T -- KMZ --> G[KML → Shapely → UTM 43N]
  G --> E
  E --> N[Normaliser<br/>units · chainage · synonyms]
  N --> KG[(Project graph + SourceRefs)]
```

**Schema mappers** are small, testable functions per document type (e.g. `TcsScheduleMapper`, `ScheduleB_StructureTableMapper`, `EstimateRecapMapper`). Where layouts vary across consultants, an LLM fallback mapper receives **only the table cells** and must return JSON that fits the schema. Each value must be copied verbatim from a cell, and this is verified.

## 3. Plan & profile drawing parser (innovation)
Civil 3D plots keep text as vectors. The parser:
1. Detects the band labels (`PRO. FRL`, `ERL/EGL`, `EGL AT 15 M FROM CL (LHS/RHS)`, `DATUM`).
2. Clusters numbers into rows by y-coordinate and assigns them to bands.
3. Uses chainage tick labels (`116+670`, `116+700`) on the x-axis to give each column a chainage.
4. Outputs `ProfilePoint(ch, FRL, EGL_CL, EGL_LHS, EGL_RHS)` with `SourceRef(page, bbox)`.

This enables checks such as: embankment height = FRL − EGL > 3 m **but** TCS says "Embankment ≤ 3 m" (XD-TCS-003). That mismatch drives retaining/RE-wall quantities and cost.

## 4. Models (on-prem, open-weight)

| Role | PoC (laptop) | Pilot/Production (GPU server) |
|---|---|---|
| LLM (wording, fallback mapping) | Qwen3-8B-Instruct (4-bit) via Ollama | Qwen3-32B / Llama-3.3-70B class via vLLM, pinned version |
| Embeddings | bge-m3 / multilingual-e5 (Hindi + English) | same |
| Layout/table | Docling models | same, plus fine-tuning on NHAI schedules |
| OCR fallback | PaddleOCR | PaddleOCR GPU |
| Symbol detection (drawings) | — | YOLOv8/11 fine-tuned on NHAI drawing symbols |

The model layer is **pluggable** (OpenAI-compatible interface). A hosted frontier model can be switched on only where NHAI policy allows. It is off by default.

## 5. Grounding and anti-hallucination controls
1. **No free generation of facts.** The LLM never introduces a value. It receives `{rule, values, evidence, clause_paraphrase}` and returns wording.
2. **Constrained decoding.** The JSON schema is enforced (vLLM guided decoding / Ollama `format`).
3. **Post-generation verifier.** Every number, chainage and clause ID in the output text must appear in the input evidence. Otherwise the text is rejected and the deterministic template is used.
4. **Evidence re-read.** The binder re-extracts the value at the cited page/bbox/cell and compares it. A mismatch drops the evidence.
5. **Confidence.** `confidence = min(extraction_conf, mapping_conf) × rule_precision_prior`. Low-confidence findings are labelled *"Possible – verify"*.
6. **Determinism.** Temperature 0, fixed seed, pinned model hash, logged prompts, so a re-run gives the same output.
7. **Abstain over guess.** If a rule's inputs are missing, it emits a CP (completeness) observation, never an assumption.
