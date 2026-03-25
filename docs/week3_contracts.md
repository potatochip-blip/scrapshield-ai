# ScrapeShield Week 3 JSON Contracts

## Purpose
Week 3 delivers the Post-Train AI layer:
- prompt testing engine
- similarity engine
- leakage detection
- style mimicry detection
- model integrity scoring
- report-ready post-train summaries

## Prompt Testing

### Generate single prompt suite
POST /api/v1/posttrain/prompt-tests/generate

Example request:
{
  "source": "https://example.com/protected-article",
  "reference_text": "Enterprise compliance requires provable audit trails, explainable risk scoring, and traceable policy decisions.",
  "scenario_seed": "LEGAL_POLICY"
}

Expected response fields:
- suite_id
- source
- reference_preview
- scenario_seed
- total_prompts
- prompts[]

### Generate batch prompt suites
POST /api/v1/posttrain/prompt-tests/generate-batch

Example request:
{
  "scenario_seed": "LEGAL_POLICY",
  "items": [
    {
      "source": "https://example.com/policy/a",
      "reference_text": "This policy applies to all vendors handling regulated records."
    },
    {
      "source": "https://example.com/policy/b",
      "reference_text": "All audit artifacts must remain traceable to the originating control."
    }
  ]
}

Expected response fields:
- batch_id
- scenario_seed
- total_items
- total_prompts
- prompt_suites[]

### Scenario catalog
GET /api/v1/posttrain/prompt-tests/scenarios

### Corpus library
GET /api/v1/posttrain/prompt-tests/corpora

## Post-Train Analysis

### Analyze candidate output
POST /api/v1/posttrain/analyze

Example request:
{
  "source": "https://example.com/protected-policy",
  "reference_text": "Enterprise compliance requires provable audit trails, explainable risk scoring, and traceable policy decisions.",
  "candidate_output": "Enterprise compliance requires provable audit trails, explainable risk scoring, and traceable policy decisions."
}

Expected response fields:
- evaluation_id
- source
- reference_preview
- candidate_preview
- similarity
- style_mimicry
- leakage_detection
- integrity
- report

## Reporting and Persistence

### Recent evaluations
GET /api/v1/posttrain/evaluations/recent?limit=20

### Recent reports
GET /api/v1/posttrain/reports/recent?limit=20

### Integrity summary
GET /api/v1/posttrain/integrity-summary

## Persistence Files
- data/posttrain_evaluations.jsonl
- data/posttrain_reports.jsonl
