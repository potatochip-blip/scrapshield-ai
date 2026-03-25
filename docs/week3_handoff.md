# ScrapeShield Week 3 Handoff

## Delivered
- Prompt Testing Engine
- Seeded prompt scenarios
- Batch prompt suite generation
- Sample corpora library
- Similarity engine using embeddings, n-gram overlap, and longest common span
- Leakage detection for NONE / REVIEW / PARTIAL_LEAK / VERBATIM_LEAK
- Style mimicry detection
- Model integrity score
- Report-ready post-train JSON response
- Post-train evaluation persistence
- Post-train report persistence
- Recent evaluations endpoint
- Recent reports endpoint
- Integrity summary endpoint

## Key API Endpoints
- POST /api/v1/posttrain/prompt-tests/generate
- POST /api/v1/posttrain/prompt-tests/generate-batch
- GET /api/v1/posttrain/prompt-tests/scenarios
- GET /api/v1/posttrain/prompt-tests/corpora
- POST /api/v1/posttrain/analyze
- GET /api/v1/posttrain/evaluations/recent?limit=20
- GET /api/v1/posttrain/reports/recent?limit=20
- GET /api/v1/posttrain/integrity-summary

## Output Semantics
- leakage_detection.label:
  - NONE
  - REVIEW
  - PARTIAL_LEAK
  - VERBATIM_LEAK

- integrity.action:
  - ALLOW
  - REVIEW
  - BLOCK

## Files James Should Expect
- docs/week3_contracts.md
- docs/week3_handoff.md
- docs/week3_demo_checklist.md
- examples/week3_day5_prompt_single.json
- examples/week3_day5_prompt_batch.json
- examples/week3_day5_analyze_safe.json
- examples/week3_day5_analyze_review.json
- examples/week3_day5_analyze_partial.json
- examples/week3_day5_analyze_verbatim.json
- data/posttrain_evaluations.jsonl
- data/posttrain_reports.jsonl

## Notes for James
- Keep JSON response shapes stable
- Reuse evaluation_id and report_id as external correlation handles
- Preserve leakage_detection.label and integrity.action exactly
- Preserve matched span evidence for review workflows
- Preserve integrity summary shape for dashboard rollups
- Backend persistence can later replace local JSONL without changing the API contract

## Ready for Week 4 reuse
The following Week 3 components should be reused in Runtime AI:
- similarity evidence logic
- leakage policy thresholds
- integrity scoring patterns
- explainable report structure
- persistence and summary patterns
