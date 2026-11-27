Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
# 07 · Quality, Accuracy & Evaluation

Deliverable 4 asks for a **performance/accuracy assessment**. MargDrishti-NHAI measures accuracy at three levels.

## 1. Metrics

| Level | Metric | Method | Target (PoC) | Target (pilot) |
|---|---|---|---|---|
| Extraction | Field-level precision / recall / F1 | Golden set: hand-labelled fields from the sample (TCS rows, structures, RECAP lines, curve rows) | F1 ≥ 0.95 schedules; ≥ 0.90 drawings | ≥ 0.97 / 0.93 |
| Detection | Recall on seeded defects | **DPR mutation testing** (below) | ≥ 90 % (★ rules) | ≥ 95 % |
| Detection | Precision | Manual triage of findings on the unmodified sample | ≥ 85 % | ≥ 85 % officer acceptance |
| Evidence | Citation accuracy | % of evidence pointers where re-read value = stated value | 100 % | 100 % |
| Grounding | Hallucination block rate | Red-team set of LLM outputs with injected fake numbers/clauses | 100 % blocked | 100 % |
| Performance | Runtime / memory | Full NH-753B package (~650 PDF pages + 83 sheets) | ≤ 10 min (schedule + XD checks) | ≤ 2 h for a 5,000-page DPR |
| Usefulness | Time-to-evidence | Officer locates and accepts an observation | < 1 min | < 30 s |

## 2. DPR mutation testing (our evaluation innovation)
Real DPRs have no "answer key". So we **create one**:

1. Take the sample DPR's extracted, triaged state as baseline.
2. Apply controlled mutations to copies of the source files (PDF text edits via re-generation of Excel/Word-origin tables; direct cell edits in XLSX):
   | Mutation class | Example |
   |---|---|
   | Chainage shift | TCS row 57: 138+200 → 138+250 |
   | Row deletion | Remove one VUP from DPR Table 6-10 |
   | Attribute change | Span 1×20 → 1×24 in one source only |
   | Arithmetic | Change one Abs-sheet amount by +2 % |
   | Duplicate | Copy a BOQ item into another sub-estimate |
   | Code edition | Replace IRC:SP:84-2019 with IRC:SP:84-2014 |
   | Unit | 7.5 m → 7.5 km / 750 mm |
3. Run MargDrishti-NHAI; a mutation is *caught* if an observation cites the mutated location.
4. Report recall per mutation class and per rule family, plus false positives introduced.

This gives an honest, reproducible accuracy figure, and it doubles as the CI regression suite.

## 3. Test pyramid
- **Unit:** chainage parser, unit converter, each rule (pass/fail fixtures).
- **Contract:** each extractor against golden-set snapshots.
- **Integration:** full pipeline on NH-753B → register snapshot diff.
- **Mutation:** as above.
- **UI:** Playwright smoke tests for review actions and exports.

## 4. Known limitations (to be stated honestly in the submission)
- Only one sample project, so the rules are tuned to one consultant's formats. Generalisation needs more DPRs (pilot).
- IRC code thresholds need licensed code text, so the PoC encodes a limited, expert-verified subset.
- Drawing understanding in the PoC is limited to text/geometry bands; symbol-level CV (signs, structures in plan) comes in Phase 10.
- Scanned or poor-quality PDFs rely on OCR, which has lower accuracy and is flagged with confidence.
- The system flags inconsistency; deciding **which** source is correct remains an engineering judgement for the officer.
