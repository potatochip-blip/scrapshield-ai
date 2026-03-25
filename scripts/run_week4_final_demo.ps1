$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "SCRAPESHIELD FINAL DAY 5 DEMO"

Write-Host ""
Write-Host "CHECKING SWAGGER AND OPENAPI"
$docsPage = Invoke-WebRequest -Method Get -Uri http://127.0.0.1:8000/docs
Write-Host "Swagger status:" $docsPage.StatusCode

$openApi = Invoke-RestMethod -Method Get -Uri http://127.0.0.1:8000/openapi.json
$runtimePaths = $openApi.paths.PSObject.Properties.Name | Where-Object { $_ -like "/api/v1/runtime*" } | Sort-Object
Write-Host "Runtime paths:"
$runtimePaths | ForEach-Object { Write-Host $_ }

$allowBody = Get-Content .\examples\week4_day5_final_allow.json -Raw
$reviewBody = Get-Content .\examples\week4_day5_final_review.json -Raw
$blockBody = Get-Content .\examples\week4_day5_final_block.json -Raw

Write-Host ""
Write-Host "ALLOW RESULT"
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/runtime/check -ContentType "application/json" -Body $allowBody | ConvertTo-Json -Depth 12

Write-Host ""
Write-Host "REVIEW RESULT"
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/runtime/check -ContentType "application/json" -Body $reviewBody | ConvertTo-Json -Depth 12

Write-Host ""
Write-Host "BLOCK RESULT"
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/runtime/check -ContentType "application/json" -Body $blockBody | ConvertTo-Json -Depth 12

Write-Host ""
Write-Host "RECENT RUNTIME CHECKS"
Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:8000/api/v1/runtime/checks/recent?limit=10" | ConvertTo-Json -Depth 12

Write-Host ""
Write-Host "RECENT RUNTIME REPORTS"
Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:8000/api/v1/runtime/reports/recent?limit=10" | ConvertTo-Json -Depth 12

Write-Host ""
Write-Host "RUNTIME SUMMARY"
Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:8000/api/v1/runtime/summary" | ConvertTo-Json -Depth 12

Write-Host ""
Write-Host "AUDIT ARTIFACT FILES"
Get-Item .\data\runtime_checks.jsonl | Select-Object Name, Length, LastWriteTime | Format-List
Get-Item .\data\runtime_reports.jsonl | Select-Object Name, Length, LastWriteTime | Format-List

Write-Host ""
Write-Host "FINAL DOCS PACKAGE"
Get-ChildItem .\docs\SCRAPESHIELD_FINAL_SYSTEM_OVERVIEW.md,
              .\docs\RUNTIME_API_CONTRACT_FOR_JAMES.md,
              .\docs\WEEK4_FINAL_HANDOFF_JAMES.md,
              .\docs\SCRAPESHIELD_RELEASE_CHECKLIST.md |
    Select-Object Name, Length, LastWriteTime | Format-Table -AutoSize
