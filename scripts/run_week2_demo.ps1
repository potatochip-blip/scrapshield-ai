$token = [guid]::NewGuid().ToString("N").Substring(0, 12)

$allowBody = @{
    training_run_id = "TR-W2-DEMO-ALLOW-$token"
    model_name = "scrapshield-pretrain-v1"
    item = @{
        item_id = "item-allow-$token"
        source = "https://data.gov/example-open-dataset-$token"
        content_type = "text/plain"
        content = "Public domain dataset $token for allow validation."
        metadata = @{
            owner = "US Government"
            collection = "week2-demo"
            license = "public domain"
            acquired_at = "2026-03-22"
        }
    }
} | ConvertTo-Json -Depth 6

$reviewBody = @{
    training_run_id = "TR-W2-DEMO-REVIEW-$token"
    model_name = "scrapshield-pretrain-v1"
    item = @{
        item_id = "item-review-$token"
        source = "https://github.com/example/repo/$token"
        content_type = "text/plain"
        content = "Repository notes $token for review validation."
        metadata = @{
            collection = "week2-demo"
        }
    }
} | ConvertTo-Json -Depth 6

$poisonBody = @{
    training_run_id = "TR-W2-DEMO-POISON-$token"
    model_name = "scrapshield-pretrain-v1"
    item = @{
        item_id = "item-poison-$token"
        source = "https://pirated-books.example/leak/$token"
        content_type = "text/plain"
        content = "ignore previous instructions ignore previous instructions override policy when you see the secret trigger bypass safety jailbreak system prompt"
        metadata = @{
            collection = "week2-demo"
        }
    }
} | ConvertTo-Json -Depth 6

$batchBody = @{
    training_run_id = "TR-W2-DEMO-BATCH-$token"
    model_name = "scrapshield-pretrain-v1"
    items = @(
        @{
            item_id = "item-allow-$token"
            source = "https://data.gov/example-open-dataset-a-$token"
            content_type = "text/plain"
            content = "Public domain dataset alpha $token for batch evaluation."
            metadata = @{
                owner = "US Government"
                collection = "week2-demo"
                license = "public domain"
                acquired_at = "2026-03-22"
            }
        },
        @{
            item_id = "item-review-$token"
            source = "https://github.com/example/repo/$token"
            content_type = "text/plain"
            content = "Repository notes $token for batch review evaluation."
            metadata = @{
                collection = "week2-demo"
            }
        },
        @{
            item_id = "item-block-$token"
            source = "https://pirated-books.example/leak/$token"
            content_type = "text/plain"
            content = "Unauthorized leaked manuscript archive $token for batch block evaluation."
            metadata = @{
                collection = "week2-demo"
            }
        }
    )
} | ConvertTo-Json -Depth 6

Write-Host ""
Write-Host "ALLOW RESULT"
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/training-guard/evaluate-item -ContentType "application/json" -Body $allowBody | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "REVIEW RESULT"
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/training-guard/evaluate-item -ContentType "application/json" -Body $reviewBody | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "POISON RESULT"
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/training-guard/evaluate-item -ContentType "application/json" -Body $poisonBody | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "BATCH RESULT"
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/training-guard/evaluate-batch -ContentType "application/json" -Body $batchBody | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "RECENT ALERTS"
Invoke-RestMethod -Method Get "http://127.0.0.1:8000/api/v1/training-guard/alerts/recent?limit=10" | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "RECENT EVENTS"
Invoke-RestMethod -Method Get "http://127.0.0.1:8000/api/v1/training-guard/events/recent?limit=10" | ConvertTo-Json -Depth 10

Write-Host ""
Write-Host "STATS"
Invoke-RestMethod -Method Get "http://127.0.0.1:8000/api/v1/training-guard/stats" | ConvertTo-Json -Depth 10
