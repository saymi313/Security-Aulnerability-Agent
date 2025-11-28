# Security Vulnerability Agent (SVA) - API Specification

This document outlines the API specification for the Security Vulnerability Agent, including its endpoints and all valid input formats.

## Agent Endpoints

### Health Check

- **URL**: `https://security-vulnerability-agent.onrender.com/health`
- **Method**: GET
- **Description**: Verify that the agent is running and ready to receive tasks.

**Response Example**:
```json
{
  "status": "SVA is up and ready",
  "agent": "sva_agent"
}
```

### Vulnerability Scanning

- **URL**: `https://security-vulnerability-agent.onrender.com/execute`
- **Method**: POST
- **Content-Type**: application/json
- **Description**: Main endpoint that receives task assignments and performs vulnerability scans.

---

## Agent Inputs

The Security Vulnerability Agent accepts scan requests with the following parameters:

- **target**: Target system to scan (e.g., "local")
- **applications**: List of specific applications to scan (empty array for auto-detection)
- **scan_type**: Type of scan to perform ("quick", "full", "critical")

---

## Input Examples

### 1. Auto-Detect Scan (Recommended)

Automatically detects installed software and scans for vulnerabilities.

```json
{
  "message_id": "sup-msg-001",
  "sender": "supervisor",
  "recipient": "sva_agent",
  "type": "task_assignment",
  "timestamp": "2025-11-28T12:00:00Z",
  "task": {
    "action": "perform_scan",
    "target": "local",
    "applications": [],
    "scan_type": "full"
  }
}
```

### 2. Custom Application Scan

Scan specific applications by name.

```json
{
  "message_id": "sup-msg-002",
  "sender": "supervisor",
  "recipient": "sva_agent",
  "type": "task_assignment",
  "timestamp": "2025-11-28T12:00:00Z",
  "task": {
    "action": "perform_scan",
    "target": "local",
    "applications": ["python", "nginx", "openssl"],
    "scan_type": "full"
  }
}
```

### 3. Quick Scan

Faster scan with limited vulnerability queries.

```json
{
  "message_id": "sup-msg-003",
  "sender": "supervisor",
  "recipient": "sva_agent",
  "type": "task_assignment",
  "timestamp": "2025-11-28T12:00:00Z",
  "task": {
    "action": "perform_scan",
    "target": "local",
    "applications": ["chrome", "firefox"],
    "scan_type": "quick"
  }
}
```

### 4. Critical Vulnerabilities Only

Scan for critical severity vulnerabilities only.

```json
{
  "message_id": "sup-msg-004",
  "sender": "supervisor",
  "recipient": "sva_agent",
  "type": "task_assignment",
  "timestamp": "2025-11-28T12:00:00Z",
  "task": {
    "action": "perform_scan",
    "target": "local",
    "applications": [],
    "scan_type": "critical"
  }
}
```

---

## Output Format

### Success Response

```json
{
  "message_id": "sva-uuid-abc-123",
  "sender": "sva_agent",
  "recipient": "supervisor",
  "type": "completion_report",
  "related_message_id": "sup-msg-001",
  "status": "SUCCESS",
  "timestamp": "2025-11-28T12:05:23Z",
  "results": {
    "summary": "8 vulnerabilities found (2 Critical, 3 High, 2 Medium, 1 Low)",
    "total_vulnerabilities": 8,
    "critical": 2,
    "high": 3,
    "medium": 2,
    "low": 1,
    "report_json_url": "https://security-vulnerability-agent.onrender.com/reports/scan-20251128-120523.json",
    "report_html_url": "https://security-vulnerability-agent.onrender.com/reports/scan-20251128-120523.html",
    "from_cache": false,
    "scan_id": "scan-20251128-120523",
    "target": "local",
    "scan_type": "full",
    "duration_seconds": 45.32,
    "applications_scanned": ["python", "nginx", "openssl"],
    "not_installed": [],
    "demo_apps": ["nginx", "openssl"]
  }
}
```

### Error Response

```json
{
  "message_id": "sva-uuid-error-456",
  "sender": "sva_agent",
  "recipient": "supervisor",
  "type": "completion_report",
  "related_message_id": "sup-msg-005",
  "status": "FAILED",
  "error": "Invalid action specified",
  "timestamp": "2025-11-28T12:10:00Z"
}
```

---

## Scan Types

| Type | Description | Speed | Use Case |
|------|-------------|-------|----------|
| `quick` | Basic scan with limited queries | Fast | Quick checks |
| `full` | Comprehensive scan with detailed analysis | Medium | Complete assessment |
| `critical` | Only critical severity vulnerabilities | Medium | High-priority issues |

---

## Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `summary` | string | Human-readable summary of results |
| `total_vulnerabilities` | integer | Total number of vulnerabilities found |
| `critical` | integer | Count of critical severity issues |
| `high` | integer | Count of high severity issues |
| `medium` | integer | Count of medium severity issues |
| `low` | integer | Count of low severity issues |
| `report_json_url` | string | URL to detailed JSON report |
| `report_html_url` | string | URL to formatted HTML report |
| `from_cache` | boolean | Whether results came from cache |
| `scan_id` | string | Unique identifier for the scan |
| `applications_scanned` | array | List of applications that were scanned |
| `not_installed` | array | Applications requested but not installed |
| `demo_apps` | array | Applications using demo data |

---

## Notes

1. **Auto-Detection**: When `applications` is an empty array, the agent automatically detects installed software.

2. **Caching**: The agent uses Long-Term Memory (LTM) to cache identical scan results for 24 hours, improving response times.

3. **Reports**: Both JSON and HTML reports are generated and accessible via the provided URLs. Reports are stored in memory for Render compatibility.

4. **Demo Data**: For demonstration purposes, some applications (e.g., nginx, openssl) may use demo vulnerability data if not installed on the system.

5. **Not Installed**: Applications specified in the request but not found on the system are listed in `not_installed` and skipped from scanning.

---

## Additional Endpoints (Optional)

### List Reports
- **URL**: `https://security-vulnerability-agent.onrender.com/reports/list`
- **Method**: GET

### Cache Statistics
- **URL**: `https://security-vulnerability-agent.onrender.com/cache/stats`
- **Method**: GET

### Cache Cleanup
- **URL**: `https://security-vulnerability-agent.onrender.com/cache/cleanup`
- **Method**: POST

---

## Contact

**Agent Name**: Security Vulnerability Agent (SVA)

**Production URL**: https://security-vulnerability-agent.onrender.com

**GitHub Repository**: https://github.com/saymi313/Security-Vulnerability-Agent

**Documentation**: See SUPERVISOR_INTEGRATION.md for detailed examples

