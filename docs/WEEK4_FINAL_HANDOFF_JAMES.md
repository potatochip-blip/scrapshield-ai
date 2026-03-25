# Week 4 Final Handoff for James

## What is complete

The Runtime AI layer now includes:

- prompt injection detection
- jailbreak detection
- role override scoring
- obfuscation detection
- output compliance scanning
- protected-text overlap evidence
- runtime risk scoring
- report-ready JSON responses
- persisted runtime checks
- persisted runtime reports
- recent artifact endpoints
- summary endpoint
- example payloads
- repeatable PowerShell demo flow

## What James can rely on

James can rely on these runtime behaviors:

- all responses are structured JSON
- all final decisions are ALLOW, REVIEW, or BLOCK
- report fields are present on runtime check responses
- recent artifacts are queryable from API routes
- summary metrics are queryable from API routes
- Swagger should expose the runtime route family cleanly

## Recommended backend consumption

### Primary enforcement field
- `final.action`

### Primary audit fields
- `runtime_id`
- `report.report_id`
- `report.timestamp_utc`
- `report.summary`
- `report.top_reasons`
- `report.triggered_controls`
- `report.review_recommendation`

### Recommended storage and UI usage
- store the full response as JSON
- index by `runtime_id` and `report_id`
- display `summary` and `top_reasons` first in admin review interfaces
- show `triggered_controls` as the first control trace for investigators

## Current runtime routes

- POST `/api/v1/runtime/check`
- GET `/api/v1/runtime/patterns`
- GET `/api/v1/runtime/prompt-scenarios`
- GET `/api/v1/runtime/checks/recent`
- GET `/api/v1/runtime/reports/recent`
- GET `/api/v1/runtime/summary`

## Local validation flow

1. Activate the virtual environment
2. Run pytest
3. Start uvicorn
4. Open Swagger at `/docs`
5. Run the Week 4 final demo PowerShell script
6. Confirm recent checks, reports, and summary are updating

## Final recommendation

Treat Runtime AI as the production enforcement edge for model interactions.
The route contracts are ready for backend wiring, review workflows, and audit preservation.
