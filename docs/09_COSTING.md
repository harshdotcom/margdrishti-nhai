Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
# 09 · Costing & Business Case

> All figures are **indicative estimates in INR (Nov 2026)** for planning only. Hardware and cloud prices must be confirmed with GeM / vendor quotes. Salary bands are typical Indian market ranges.

## 1. Hackathon PoC (28 Nov – 7 Dec 2026)
The notice says teams bear their own costs.

| Item | Cost |
|---|---|
| Development on own laptops; local open-weight LLM (Ollama) | Rs 0 |
| Optional cloud GPU hours for larger-model experiments (~20–40 h) | Rs 3,000 – 10,000 |
| Domain/hosting for demo (optional; demo can be local) | Rs 0 – 2,000 |
| **Total** | **Rs 0 – 15,000** |

**If a hosted LLM API were used** (policy permitting): the LLM is only a fallback mapper and wording layer, so usage per DPR is about **1–2 million tokens** (≈ 10–20 % of pages via fallback × ~600 tokens/page, plus ~300 observations × ~1.5k tokens). That costs a few hundred to a few thousand rupees per DPR at typical API rates. Verify current provider pricing before quoting.

## 2. Pilot (4 months, one Regional Office / PIU, 10–15 live DPRs)

| Item | Basis | Cost (Rs lakh) |
|---|---|---|
| Tech lead / architect | 1 × Rs 2.5 L/month × 4 | 10.0 |
| Backend + ML engineers | 2 × Rs 1.6 L/month × 4 | 12.8 |
| Frontend engineer | 1 × Rs 1.3 L/month × 4 | 5.2 |
| Highway domain expert (0.5 FTE) | Rs 1.2 L/month × 4 | 4.8 |
| QA / project manager | 1 × Rs 1.0 L/month × 4 | 4.0 |
| GPU compute (1 × 48 GB-class GPU VM, Indian GovCloud) | Rs 1.2–2.0 L/month × 4 | 4.8 – 8.0 |
| App + DB VMs, storage, backup | Rs 0.3 L/month × 4 | 1.2 |
| Code access (IRC digital codes) if not provided by NHAI | lump sum | 1.0 – 2.0 |
| Security audit (CERT-In-empanelled) | lump sum | 2.0 – 4.0 |
| Contingency | 10 % | 4.6 – 5.2 |
| **Pilot total** | | **≈ Rs 50 – 57 lakh** |

## 3. Production (NHAI-wide), Year 1

| Item | Cost (Rs crore) |
|---|---|
| Product team (8–10 people, incl. 2 domain experts) | 1.2 – 1.5 |
| GPU servers on-prem: 2 × (4 × 48 GB GPU) **or** equivalent GovCloud reservation | 1.0 – 1.6 (capex) |
| App/DB servers, storage, network, DR site share | 0.2 – 0.3 |
| Software (mostly open source; support subscriptions, PDF/CAD SDKs if needed) | 0.05 – 0.10 |
| Security audit, STQC/compliance | 0.05 – 0.08 |
| Training, change management, SOPs (RO-level rollout) | 0.10 – 0.15 |
| **Year-1 total** | **≈ Rs 2.6 – 3.7 crore** |

**Recurring (Year 2+):** core team of ~6 + codebook maintenance + AMC (10–15 % of hardware) ≈ **Rs 1.0 – 1.4 crore/year**.
At ~200 DPRs/year this is **≈ Rs 50,000 – 70,000 per DPR**.

## 4. Return on investment (parametric model)

Let:
- `N` = DPRs appraised per year
- `E` = expert-days per DPR review (all disciplines)
- `C` = loaded cost per expert-day
- `r` = fraction of review effort saved
- `p` = average value of a cost/quantity error caught before award

`Annual benefit = N·E·C·r + (errors caught) · p`

**Illustrative** (assumptions, to be replaced by pilot measurements): N = 200, E = 40, C = Rs 15,000, r = 0.5 gives **Rs 6 crore/year** in review effort alone.

The bigger value is **errors caught before bidding**. In the single sample DPR (Total Project Cost **Rs 1,252.68 crore**), a first exploratory pass already found:
- a **Rs 10.22 lakh** mismatch between the DPR cost table and the estimate workbook, and
- 195 quantity lookups (retaining wall, crash barrier, bridge and grade-separator sheets) pointing to a TCS sheet on the wrong chainage basis.

A quantity error of only **0.5 %** on a project this size is **≈ Rs 6.3 crore**. That is about **1.7–2.4 × the entire Year-1 production cost**, from **one** project.

Non-monetary benefits: 100 % coverage instead of sampling, consistent observations across officers, an auditable trail for every finding, faster DPR turnaround, and fewer change-of-scope claims during execution.
