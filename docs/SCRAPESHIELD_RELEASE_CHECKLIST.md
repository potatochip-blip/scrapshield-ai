# ScrapeShield Release Checklist

## Core Product Readiness

- [ ] All 4 phases are implemented
- [ ] APIs start locally without errors
- [ ] Swagger loads
- [ ] Structured JSON is returned by all major routes
- [ ] Explainable reasons exist for policy decisions
- [ ] ALLOW / REVIEW / BLOCK semantics are consistent

## Runtime Readiness

- [ ] `/api/v1/runtime/check` returns `report`
- [ ] `/api/v1/runtime/patterns` works
- [ ] `/api/v1/runtime/prompt-scenarios` works
- [ ] `/api/v1/runtime/checks/recent` works
- [ ] `/api/v1/runtime/reports/recent` works
- [ ] `/api/v1/runtime/summary` works

## Audit and Evidence

- [ ] Runtime checks are persisted
- [ ] Runtime reports are persisted
- [ ] Risk reasons are preserved
- [ ] Triggered controls are preserved
- [ ] Review recommendation is preserved

## Handoff Readiness

- [ ] James runtime API contract exists
- [ ] Week 4 handoff doc exists
- [ ] Example payloads exist
- [ ] Final PowerShell demo exists
- [ ] Final tests pass

## Final Packaging

- [ ] `python -m pytest` passes
- [ ] demo script runs cleanly
- [ ] Swagger route family is visible
- [ ] Git working tree reviewed
- [ ] final commit created
