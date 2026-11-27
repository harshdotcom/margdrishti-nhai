Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
# 08 · Security, Confidentiality & Deployment

## 1. Data handling (hackathon)
- The sample DPR is for hackathon use only. It is not shared, published, or committed (`data/` is git-ignored).
- The default pipeline is **fully offline** (local models). Any hosted AI service is **off** unless the team deliberately enables it for the hackathon purpose.
- The submitted source code contains **no sample data**. Sample outputs are included as deliverables because the notice requires them.

## 2. Production security model
| Control | Implementation |
|---|---|
| Data residency | On-prem NHAI DC or MeitY-empanelled GovCloud in India; no external model APIs by default |
| Identity | Keycloak OIDC federated with NHAI AD; MFA for admins |
| Authorisation | RBAC: Viewer, Reviewer (discipline-scoped), Principal Expert, Codebook Admin, System Admin; project-level ACLs |
| Encryption | TLS 1.2+ in transit; AES-256 at rest (DB, object store, backups) |
| Audit | Append-only audit log: uploads, rule runs (with codebook & model versions), every review action with user + timestamp |
| Integrity | SHA-256 for every submitted file; observations reference the file hash, so evidence cannot drift |
| AI safety | Prompts and outputs logged; JSON-schema-constrained; verifier gate; no auto-issue to consultants without officer action |
| Compliance | CERT-In guidelines, CERT-In-empanelled audit before go-live; GIGW for UI; DPDP Act 2023 for any personal data (e.g. land-owner names in LA annexures, which are masked in exports) |
| Backup / DR | Daily backups, 30-day retention, quarterly restore drill; RPO 24 h / RTO 8 h (pilot) |

## 3. Deployment topologies
```mermaid
flowchart TB
  subgraph PoC[Hackathon PoC - one machine]
    dc[docker compose: api · worker · postgres · minio · ollama · ui]
  end
  subgraph Prod[Production - NHAI DC / GovCloud]
    lb[Ingress / WAF] --> api[API pods x3]
    api --> q[Redis]
    q --> w[CPU worker pool]
    q --> g[GPU pool: vLLM, OCR, layout]
    api --> pg[(PostgreSQL HA + PostGIS + pgvector)]
    w --> s3[(Object store)]
    kc[Keycloak ↔ NHAI AD] --> api
    mon[Prometheus · Grafana · Loki] -.-> api & w & g
  end
```
