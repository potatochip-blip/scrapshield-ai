# ScrapeShield Week 2 Handoff

## Delivered
- Dataset Gatekeeper
- Poisoning detection
- Alert engine
- Training monitor
- Item evaluation endpoint
- Batch evaluation endpoint
- Recent alerts endpoint
- Recent events endpoint
- Training Guard stats endpoint
- Batch anomaly aggregation
- Same-domain concentration detection
- Same-source concentration detection
- Same-fingerprint concentration detection

## Key Endpoints
- POST /api/v1/training-guard/evaluate-item
- POST /api/v1/training-guard/evaluate-batch
- GET /api/v1/training-guard/alerts/recent?limit=20
- GET /api/v1/training-guard/events/recent?limit=20
- GET /api/v1/training-guard/stats

## Local Files
- data/training_alerts.jsonl
- data/training_events.jsonl
- docs/week2_contracts.md
- examples/week2_allow_item.json
- examples/week2_review_item.json
- examples/week2_poison_item.json
- examples/week2_batch.json

## Notes for James
- Keep all response shapes stable
- Preserve passport_id, decision, training_risk_score, poison_score, alert_code, severity
- Replace local JSONL persistence with backend-managed storage later
- Reuse current explainable fields in backend review dashboards
- Preserve ALLOW / REVIEW / BLOCK semantics exactly
