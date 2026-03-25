# ScrapeShield Week 2 JSON Contracts

## Evaluate Item
POST /api/v1/training-guard/evaluate-item

### Request
    {
      "training_run_id": "TR-2026-0001",
      "model_name": "scrapshield-pretrain-v1",
      "item": {
        "item_id": "item-001",
        "source": "https://example.com/data",
        "content_type": "text/plain",
        "content": "dataset text here",
        "metadata": {
          "owner": "Example Org",
          "collection": "training-batch-a"
        }
      }
    }

### Response shape
- passport
- poison
- gatekeeper
- alerts

## Evaluate Batch
POST /api/v1/training-guard/evaluate-batch

### Request
    {
      "training_run_id": "TR-2026-0002",
      "model_name": "scrapshield-pretrain-v1",
      "items": []
    }

### Response shape
- training_run_id
- overall_decision
- overall_risk_score
- summary
- alerts
- insights
- items

## Recent Alerts
GET /api/v1/training-guard/alerts/recent?limit=20

## Recent Events
GET /api/v1/training-guard/events/recent?limit=20

## Stats
GET /api/v1/training-guard/stats
