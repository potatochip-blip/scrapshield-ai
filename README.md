# ScrapeShield AI

Production-ready Week 1 backbone for ScrapeShield's Pre-Train Dataset Intelligence.

## Features

- FastAPI application scaffold
- Health endpoint
- Dataset scanning endpoint
- Text normalization
- SHA256 fingerprinting
- Sentence-transformer embeddings
- License detection
- Explainable trust scoring
- Data Passport generation
- Basic test coverage

## ScrapeShield Product Integration Setup

ScrapeShield is the AI security and governance service for the product. It exposes modular, API-ready, structured JSON endpoints for:

- Pre-Train Dataset Intelligence
- Training Guard
- Post-Train Leakage Detection
- Runtime AI Protection

### Recommended integration architecture

Use this split in production:

- **Frontend** authenticates users with the product auth layer.
- **Backend** enforces auth, RBAC, tenant context, request IDs, policy config, and persistence.
- **ScrapeShield AI service** performs the AI security analysis and returns structured JSON decisions.

Recommended flow:

1. User interacts with frontend.
2. Frontend calls product backend.
3. Backend validates auth/session and resolves tenant/policy.
4. Backend calls ScrapeShield AI endpoints.
5. Backend stores results in PostgreSQL/Supabase.
6. Frontend displays review queues, reports, summaries, and evidence.

> Do not expose the AI service directly to the public internet without backend/API protection.

---

## Prerequisites

- Python 3.11+ recommended
- Git
- PowerShell (Windows)
- Optional for product integration:
  - PostgreSQL / Supabase
  - Redis
  - Frontend app running separately
  - Backend gateway/service owned by James

---

## 1. Clone the repository

```powershell
git clone https://github.com/YOUR-ORG-OR-USER/scrapshield-ai.git
cd scrapshield-ai
```

## 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## 3. Install dependencies

If your project uses `pyproject.toml`:

```powershell
pip install -U pip
pip install .
```

If your project uses dev extras or a requirements file, use the repo's preferred install path instead.

## 4. Configure environment variables

```powershell
Copy-Item .\.env.example .\.env
```

Then edit `.env` and set the values for your machine and environment.

At minimum for local development:
- `HOST`
- `PORT`
- `API_V1_PREFIX`
- `ALLOWED_ORIGINS`

For product integration:
- `DATABASE_URL`
- `SUPABASE_URL`
- `SUPABASE_ANON_KEY`
- `SUPABASE_SERVICE_ROLE_KEY`
- `REDIS_URL`
- `INTERNAL_API_KEY` or JWT settings

## 5. Run tests

```powershell
python -m pytest
```

## 6. Start the API locally

```powershell
python -m uvicorn app.main:app --reload
```

Open:
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI: `http://127.0.0.1:8000/openapi.json`

---

## Expected API surface

The service is designed to return structured JSON across all major modules.

Typical route families include:
- `/api/v1/pretrain/*`
- `/api/v1/training_guard/*`
- `/api/v1/posttrain/*`
- `/api/v1/runtime/*`

Runtime examples include:
- `POST /api/v1/runtime/check`
- `GET /api/v1/runtime/patterns`
- `GET /api/v1/runtime/prompt-scenarios`
- `GET /api/v1/runtime/checks/recent`
- `GET /api/v1/runtime/reports/recent`
- `GET /api/v1/runtime/summary`

---

## Production handoff guidance

### Backend responsibilities
The backend layer should:
- authenticate users
- enforce RBAC
- resolve tenant context
- apply policy versions / thresholds
- add request IDs
- store full ScrapeShield responses in PostgreSQL/Supabase
- manage review queues and audit history

The backend should treat structured fields as the source of truth, especially:
- decision/action
- risk score
- reasons
- evidence
- report IDs
- timestamps
- tenant/request identifiers

### Frontend responsibilities
The frontend should consume backend-managed data and render:
- dataset scans and passports
- training alerts
- post-train reports
- runtime decisions
- review queues
- audit/evidence panels
- summary dashboards

### Do not commit
Do not commit:
- `.venv`
- caches
- editor junk
- real `.env` values
- generated production logs
- generated local JSONL artifacts

### Do commit
Commit:
- source code
- tests
- docs
- examples
- scripts
- `.env.example`
- integration contracts
- setup instructions

---

## Safe development workflow

### Local AI development
Use local file artifacts for quick iteration and demos.

### Production integration
Move persistence to backend-managed PostgreSQL/Supabase and treat local JSONL as development-only.

### Policy and tenant management
Thresholds like maximum similarity and license blocking rules should be managed by the backend as tenant-level policy, not hardcoded forever in the AI service.

---

## Quickstart commands (Windows / PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -U pip
pip install .
Copy-Item .\.env.example .\.env
python -m pytest
python -m uvicorn app.main:app --reload
```
