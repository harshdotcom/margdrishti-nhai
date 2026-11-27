Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
Failed to create stream fd: Operation not permitted
# 05 · Technology Stack

| Layer | Choice | Licence | Why |
|---|---|---|---|
| Language | Python 3.12 (backend), TypeScript (frontend) | — | Best document/AI ecosystem |
| API | FastAPI + Pydantic v2 | MIT | Typed schemas = observation contract |
| Jobs | Celery or Dramatiq + Redis | BSD | Long-running parallel extraction |
| PDF text & coords | pdfplumber, pypdfium2, Poppler (`pdftotext`) | MIT / Apache / GPL (CLI only) | **Avoid PyMuPDF in the product** (AGPL) unless a commercial licence is bought |
| Layout & tables | Docling | MIT | Strong on Word/Excel-exported PDFs, runs offline |
| OCR fallback | PaddleOCR | Apache-2.0 | Accurate, GPU-capable |
| Excel | openpyxl (values + formulas), `formulas` / `pycel` for recomputation | MIT / EUPL / GPL — check before shipping | Formula lineage and recompute |
| GIS | Shapely, pyproj, fastkml; PostGIS | BSD / MIT / GPL (server) | Alignment, linear referencing, UTM 43N |
| Database | PostgreSQL 16 + PostGIS + pgvector | PostgreSQL | One store for graph, geometry, vectors, audit |
| Object storage | MinIO | AGPL (unmodified server use) / S3 in cloud | Raw files, page images |
| LLM serving | Ollama (PoC), vLLM (pilot/prod) | MIT / Apache | OpenAI-compatible, guided JSON |
| Models | Qwen3 family, bge-m3 | Apache-2.0 / MIT | Open weights, on-prem |
| Rules | Python rule modules + YAML metadata; pytest | — | Rules-as-code, unit-tested |
| Frontend | React + Vite + TypeScript, PDF.js, AG Grid (community), Leaflet | MIT / Apache | Evidence viewer, register grid, chainage map |
| Reports | openpyxl (XLSX), WeasyPrint (PDF), python-docx | BSD / MIT | NHAI-style registers |
| Auth | Keycloak (OIDC); NHAI AD/LDAP federation | Apache-2.0 | SSO, RBAC |
| Observability | OpenTelemetry, Prometheus, Grafana, Loki | Apache / AGPL | Per-stage latency, rule precision dashboards |
| Packaging | Docker Compose (PoC/pilot), Helm on Kubernetes (prod) | Apache | Repeatable deployment |
| CI | GitHub Actions / GitLab CI: ruff, mypy, pytest, golden-set regression | — | Quality gates |

**Hackathon minimum:** Python + FastAPI + pdfplumber + Docling + openpyxl + Shapely + SQLite/Postgres + Ollama (optional) + a Streamlit or React workbench. React is preferred for the demo polish if time allows. Streamlit is the fallback.
