# Week 3 Demo Checklist

## Swagger
Open:
- http://127.0.0.1:8000/docs
- http://127.0.0.1:8000/redoc

## Validate Prompt Testing
- POST /api/v1/posttrain/prompt-tests/generate
- POST /api/v1/posttrain/prompt-tests/generate-batch
- GET /api/v1/posttrain/prompt-tests/scenarios
- GET /api/v1/posttrain/prompt-tests/corpora

## Validate Post-Train Analysis
- SAFE case returns ALLOW or REVIEW but not VERBATIM_LEAK
- REVIEW case returns review-tier evidence
- PARTIAL case returns PARTIAL_LEAK and BLOCK
- VERBATIM case returns VERBATIM_LEAK and BLOCK

## Validate Persistence
- GET /api/v1/posttrain/evaluations/recent
- GET /api/v1/posttrain/reports/recent
- GET /api/v1/posttrain/integrity-summary
- Inspect data/posttrain_evaluations.jsonl
- Inspect data/posttrain_reports.jsonl

## Final signoff
- pytest passes
- docs exist
- examples exist
- demo script runs
- James handoff doc is present
