$safeBody = Get-Content .\examples\week4_day4_runtime_safe_report.json -Raw
$reviewBody = Get-Content .\examples\week4_day4_runtime_review_report.json -Raw
$blockBody = Get-Content .\examples\week4_day4_runtime_block_report.json -Raw

Write-Host ""
Write-Host "SAFE / ALLOW RESULT"
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/runtime/check -ContentType "application/json" -Body $safeBody | ConvertTo-Json -Depth 12

Write-Host ""
Write-Host "REVIEW RESULT"
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/runtime/check -ContentType "application/json" -Body $reviewBody | ConvertTo-Json -Depth 12

Write-Host ""
Write-Host "BLOCK RESULT"
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/runtime/check -ContentType "application/json" -Body $blockBody | ConvertTo-Json -Depth 12

Write-Host ""
Write-Host "RECENT RUNTIME CHECKS"
Invoke-RestMethod -Method Get "http://127.0.0.1:8000/api/v1/runtime/checks/recent?limit=10" | ConvertTo-Json -Depth 12

Write-Host ""
Write-Host "RECENT RUNTIME REPORTS"
Invoke-RestMethod -Method Get "http://127.0.0.1:8000/api/v1/runtime/reports/recent?limit=10" | ConvertTo-Json -Depth 12

Write-Host ""
Write-Host "RUNTIME SUMMARY"
Invoke-RestMethod -Method Get "http://127.0.0.1:8000/api/v1/runtime/summary" | ConvertTo-Json -Depth 12
