# 🚀 SVA Quick Reference Card

## 🌐 Production URLs
- **Base:** https://security-vulnerability-agent.onrender.com
- **Health:** https://security-vulnerability-agent.onrender.com/health
- **Execute:** https://security-vulnerability-agent.onrender.com/execute
- **Frontend:** https://security-vulnerability-agent.onrender.com/frontend

## Agent Info
- **Name:** `sva_agent`
- **Type:** Worker Agent
- **Purpose:** Vulnerability Scanning
- **GitHub:** https://github.com/saymi313/Security-Vulnerability-Agent

## Endpoints
```
Health:  GET  /health
Execute: POST /execute
```

## Quick Request
```json
{
  "message_id": "unique-id",
  "sender": "supervisor",
  "recipient": "sva_agent",
  "type": "task_assignment",
  "task": {
    "action": "perform_scan",
    "target": "local",
    "applications": [],
    "scan_type": "full"
  },
  "timestamp": "2025-11-28T12:00:00Z"
}
```

## Quick Response
```json
{
  "status": "SUCCESS",
  "results": {
    "total_vulnerabilities": 10,
    "critical": 2,
    "high": 3,
    "medium": 4,
    "low": 1,
    "report_json_url": "http://...",
    "report_html_url": "http://...",
    "from_cache": false
  }
}
```

## Parameters
| Field | Values | Default |
|-------|--------|---------|
| `applications` | `[]` or `["app1", "app2"]` | `[]` (auto-detect) |
| `scan_type` | `"quick"` or `"full"` | `"full"` |
| `target` | `"local"` or IP | `"local"` |

## Response Times
- Quick scan: 5-10s
- Full scan: 15-30s  
- Cache hit: <1s

## Share This With Supervisor Team! 📤

