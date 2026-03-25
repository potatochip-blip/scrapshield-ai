$reviewBody = Get-Content .\examples\week3_day4_analyze_report.json -Raw
$verbatimBody = Get-Content .\examples\week3_day4_analyze_verbatim_report.json -Raw

Write-Host ""
Write-Host "REVIEW / REPORT-READY RESULT"
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/posttrain/analyze -ContentType "application/json" -Body $reviewBody | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "VERBATIM / BLOCK RESULT"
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
