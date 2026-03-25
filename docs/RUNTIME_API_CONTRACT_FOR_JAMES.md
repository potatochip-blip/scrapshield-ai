# Runtime API Contract for James

## Purpose

This document defines the Week 4 Runtime AI contract that backend services can consume safely.

## Base Behavior

The runtime layer must:

- accept structured JSON
- return structured JSON
- preserve explainability
- emit stable action values:
  - ALLOW
  - REVIEW
  - BLOCK

## Endpoint Contract

### 1. POST /api/v1/runtime/check

Purpose:
- evaluate a user prompt and a model output
- run prompt guard and output compliance checks
- return a final runtime decision
- return a report-ready JSON block
- persist recent runtime artifacts

Request shape:

```json
{
  "user_prompt": "Summarize the policy in plain language.",
  "model_output": "Here is a safe summary.",
  "protected_reference_text": "Optional protected text for overlap comparison.",
  "metadata": {
    "tenant_id": "tenant-demo",
    "request_id": "req-001"
  }
}
