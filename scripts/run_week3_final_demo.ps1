Write-Host ""
Write-Host "PROMPT SUITE SINGLE"
$promptSingle = Get-Content .\examples\week3_day5_prompt_single.json -Raw
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/posttrain/prompt-tests/generate -ContentType "application/json" -Body $promptSingle | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "PROMPT SUITE BATCH"
$promptBatch = Get-Content .\examples\week3_day5_prompt_batch.json -Raw
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/posttrain/prompt-tests/generate-batch -ContentType "application/json" -Body $promptBatch | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "SCENARIOS"
Invoke-RestMethod -Method Get http://127.0.0.1:8000/api/v1/posttrain/prompt-tests/scenarios | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "CORPORA"
Invoke-RestMethod -Method Get http://127.0.0.1:8000/api/v1/posttrain/prompt-tests/corpora | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "SAFE ANALYSIS"
$safeBody = Get-Content .\examples\week3_day5_analyze_safe.json -Raw
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/posttrain/analyze -ContentType "application/json" -Body $safeBody | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "REVIEW ANALYSIS"
$reviewBody = Get-Content .\examples\week3_day5_analyze_review.json -Raw
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/posttrain/analyze -ContentType "application/json" -Body $reviewBody | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "PARTIAL ANALYSIS"
$partialBody = Get-Content .\examples\week3_day5_analyze_partial.json -Raw
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/posttrain/analyze -ContentType "application/json" -Body $partialBody | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "VERBATIM ANALYSIS"
$verbatimBody = Get-Content .\examples\week3_day5_analyze_verbatim.json -Raw
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/posttrain/analyze -ContentType "application/json" -Body $verbatimBody | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "RECENT EVALUATIONS"
Invoke-RestMethod -Method Get "http://127.0.0.1:8000/api/v1/posttrain/evaluations/recent?limit=10" | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "RECENT REPORTS"
Invoke-RestMethod -Method Get "http://127.0.0.1:8000/api/v1/posttrain/reports/recent?limit=10" | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "INTEGRITY SUMMARY"
Invoke-RestMethod -Method Get "http://127.0.0.1:8000/api/v1/posttrain/integrity-summary" | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "LOCAL PERSISTENCE FILES"
Get-Content .\data\posttrain_evaluations.jsonl
Get-Content .\data\posttrain_reports.jsonl
