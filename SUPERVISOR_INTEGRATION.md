# 🤝 Supervisor Integration Guide

## Security Vulnerability Agent (SVA) Integration

This document provides everything the **Supervisor Agent** needs to integrate with the **Security Vulnerability Agent (SVA)**.

---

## 📋 Agent Information

| Property | Value |
|----------|-------|
| **Agent Name** | `sva_agent` |
| **Type** | Worker Agent |
| **Purpose** | Automated vulnerability scanning and security auditing |
| **Capabilities** | `vulnerability_scan`, `security_audit`, `cve_detection` |
| **Status** | Production Ready ✅ |

---

## 🌐 Deployment Information

### **Production (Render.com):** 🟢 **LIVE**
```
Base URL: https://security-vulnerability-agent.onrender.com
Health Check: https://security-vulnerability-agent.onrender.com/health
Execute Endpoint: https://security-vulnerability-agent.onrender.com/execute
Frontend: https://security-vulnerability-agent.onrender.com/frontend
```

### **Local Development:**
```
Base URL: http://localhost:8000
Health Check: http://localhost:8000/health
Execute Endpoint: http://localhost:8000/execute
```

### **GitHub Repository:**
```
https://github.com/saymi313/Security-Vulnerability-Agent
```

---

## 📡 API Endpoints for Supervisor

### **1. Health Check**
```http
GET /health
```

**Response:**
```json
{
  "status": "SVA is up and ready",
  "agent": "sva_agent",
  "timestamp": "2025-11-28T12:00:00.123456"
}
```

**Use Case:** Supervisor should check this before sending tasks.

---

### **2. Execute Task (Main Integration Point)**
```http
POST /execute
Content-Type: application/json
```

**Request Format (What Supervisor Sends):**
```json
{
  "message_id": "uuid-v4-string",
  "sender": "supervisor",
  "recipient": "sva_agent",
  "type": "task_assignment",
  "task": {
    "action": "perform_scan",
    "target": "local",
    "applications": ["chrome", "nginx", "python"],
    "scan_type": "full"
  },
  "timestamp": "2025-11-28T12:00:00Z"
}
```

**Response Format (What Supervisor Receives):**
```json
{
  "message_id": "new-uuid-v4",
  "sender": "sva_agent",
  "recipient": "supervisor",
  "type": "completion_report",
  "related_message_id": "original-message-id",
  "status": "SUCCESS",
  "results": {
    "summary": "10 vulnerabilities found (2 Critical, 3 High, 4 Medium, 1 Low)",
    "total_vulnerabilities": 10,
    "critical": 2,
    "high": 3,
    "medium": 4,
    "low": 1,
    "report_json_url": "http://localhost:8000/reports/scan-20251128-120000.json",
    "report_html_url": "http://localhost:8000/reports/scan-20251128-120000.html",
    "from_cache": false,
    "duration_seconds": 12.5,
    "applications_scanned": ["chrome", "python"],
    "not_installed": ["nginx"],
    "demo_apps": []
  },
  "timestamp": "2025-11-28T12:00:12Z"
}
```

**Error Response:**
```json
{
  "message_id": "new-uuid-v4",
  "sender": "sva_agent",
  "recipient": "supervisor",
  "type": "completion_report",
  "related_message_id": "original-message-id",
  "status": "FAILED",
  "error": "Error description here",
  "timestamp": "2025-11-28T12:00:00Z"
}
```

---

## 📝 Request Parameters Explained

### **Required Fields:**

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `message_id` | string | Unique identifier for the request | `"scan-001-20251128"` |
| `sender` | string | Always `"supervisor"` | `"supervisor"` |
| `recipient` | string | Always `"sva_agent"` | `"sva_agent"` |
| `type` | string | Always `"task_assignment"` | `"task_assignment"` |
| `task` | object | Task details (see below) | `{...}` |
| `timestamp` | string | ISO-8601 timestamp | `"2025-11-28T12:00:00Z"` |

### **Task Object:**

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `action` | string | ✅ Yes | Always `"perform_scan"` | `"perform_scan"` |
| `target` | string | ✅ Yes | Scan target | `"local"`, `"network"`, `"192.168.1.1"` |
| `applications` | array | ❌ No | Specific apps to scan (empty = auto-detect) | `["python", "chrome"]` or `[]` |
| `scan_type` | string | ❌ No | Type of scan (default: `"full"`) | `"quick"` or `"full"` |

**Scan Types:**
- `"quick"` - Fast scan (scans 3 apps, ~5-10 seconds)
- `"full"` - Comprehensive scan (scans all detected apps, ~15-30 seconds)

**Target Options:**
- `"local"` - Scan the local system (recommended)
- `"network"` - Network scanning (limited implementation)
- IP address - Scan specific host (future feature)

---

## 📊 Response Fields Explained

### **Success Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `message_id` | string | New unique ID for this response |
| `sender` | string | Always `"sva_agent"` |
| `recipient` | string | Always `"supervisor"` |
| `type` | string | Always `"completion_report"` |
| `related_message_id` | string | Original request's `message_id` |
| `status` | string | `"SUCCESS"` or `"FAILED"` |
| `results` | object | Scan results (see below) |
| `timestamp` | string | When scan completed |

### **Results Object:**

| Field | Type | Description |
|-------|------|-------------|
| `summary` | string | Human-readable summary |
| `total_vulnerabilities` | number | Total CVEs found |
| `critical` | number | Critical severity count |
| `high` | number | High severity count |
| `medium` | number | Medium severity count |
| `low` | number | Low severity count |
| `report_json_url` | string | URL to JSON report |
| `report_html_url` | string | URL to HTML report |
| `from_cache` | boolean | `true` if cached, `false` if fresh scan |
| `duration_seconds` | number | How long the scan took |
| `applications_scanned` | array | Apps that were actually scanned |
| `not_installed` | array | Apps requested but not found |
| `demo_apps` | array | Apps using demo data (not detected) |

---

## 🎯 Integration Examples

### **Example 1: Quick System Scan**

**Supervisor Sends:**
```json
{
  "message_id": "quick-scan-001",
  "sender": "supervisor",
  "recipient": "sva_agent",
  "type": "task_assignment",
  "task": {
    "action": "perform_scan",
    "target": "local",
    "scan_type": "quick"
  },
  "timestamp": "2025-11-28T10:00:00Z"
}
```

**SVA Responds (5 seconds later):**
```json
{
  "message_id": "response-001",
  "sender": "sva_agent",
  "recipient": "supervisor",
  "type": "completion_report",
  "related_message_id": "quick-scan-001",
  "status": "SUCCESS",
  "results": {
    "summary": "8 vulnerabilities found (1 Critical, 2 High, 3 Medium, 2 Low)",
    "total_vulnerabilities": 8,
    "critical": 1,
    "high": 2,
    "medium": 3,
    "low": 2,
    "report_json_url": "http://localhost:8000/reports/scan-20251128-100005.json",
    "report_html_url": "http://localhost:8000/reports/scan-20251128-100005.html",
    "from_cache": false,
    "duration_seconds": 5.2,
    "applications_scanned": ["python", "git", "chrome"],
    "not_installed": [],
    "demo_apps": []
  },
  "timestamp": "2025-11-28T10:00:05Z"
}
```

---

### **Example 2: Specific Applications Scan**

**Supervisor Sends:**
```json
{
  "message_id": "specific-scan-002",
  "sender": "supervisor",
  "recipient": "sva_agent",
  "type": "task_assignment",
  "task": {
    "action": "perform_scan",
    "target": "local",
    "applications": ["python", "nginx", "mysql"],
    "scan_type": "full"
  },
  "timestamp": "2025-11-28T10:05:00Z"
}
```

**SVA Responds:**
```json
{
  "message_id": "response-002",
  "sender": "sva_agent",
  "recipient": "supervisor",
  "type": "completion_report",
  "related_message_id": "specific-scan-002",
  "status": "SUCCESS",
  "results": {
    "summary": "5 vulnerabilities found (2 High, 2 Medium, 1 Low)",
    "total_vulnerabilities": 5,
    "critical": 0,
    "high": 2,
    "medium": 2,
    "low": 1,
    "report_json_url": "http://localhost:8000/reports/scan-20251128-100520.json",
    "report_html_url": "http://localhost:8000/reports/scan-20251128-100520.html",
    "from_cache": false,
    "duration_seconds": 8.7,
    "applications_scanned": ["python"],
    "not_installed": ["nginx", "mysql"],
    "demo_apps": []
  },
  "timestamp": "2025-11-28T10:05:08Z"
}
```

**Note:** `nginx` and `mysql` were not installed, so only Python was scanned.

---

### **Example 3: Cache Hit (Same Scan Within 24 Hours)**

**Supervisor Sends (Same Request Again):**
```json
{
  "message_id": "cache-test-003",
  "sender": "supervisor",
  "recipient": "sva_agent",
  "type": "task_assignment",
  "task": {
    "action": "perform_scan",
    "target": "local",
    "applications": ["python"],
    "scan_type": "full"
  },
  "timestamp": "2025-11-28T10:10:00Z"
}
```

**SVA Responds (Instant - < 1 second):**
```json
{
  "message_id": "response-003",
  "sender": "sva_agent",
  "recipient": "supervisor",
  "type": "completion_report",
  "related_message_id": "cache-test-003",
  "status": "SUCCESS",
  "results": {
    "summary": "5 vulnerabilities found (2 High, 2 Medium, 1 Low)",
    "total_vulnerabilities": 5,
    "critical": 0,
    "high": 2,
    "medium": 2,
    "low": 1,
    "report_json_url": "http://localhost:8000/reports/scan-20251128-100520.json",
    "report_html_url": "http://localhost:8000/reports/scan-20251128-100520.html",
    "from_cache": true,
    "duration_seconds": 0.3,
    "applications_scanned": ["python"],
    "not_installed": [],
    "demo_apps": []
  },
  "timestamp": "2025-11-28T10:10:00Z"
}
```

**Note:** `from_cache: true` and instant response (0.3s)

---

## 🔄 Supervisor Workflow

### **Recommended Integration Flow:**

```
1. Supervisor receives user request for security scan
   ↓
2. Supervisor checks SVA health: GET /health
   ↓
3. If healthy, Supervisor sends task: POST /execute
   ↓
4. SVA processes scan (5-30 seconds)
   ↓
5. SVA returns completion_report
   ↓
6. Supervisor extracts results
   ↓
7. Supervisor presents to user:
   - Total vulnerabilities count
   - Severity breakdown
   - Links to detailed reports
```

### **Example Supervisor Code (Python):**

```python
import requests
from datetime import datetime
import uuid

class SupervisorAgent:
    def __init__(self):
        self.sva_url = "http://localhost:8000"
    
    def check_sva_health(self):
        """Check if SVA is available"""
        try:
            response = requests.get(f"{self.sva_url}/health", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def request_vulnerability_scan(self, applications=None, scan_type="full"):
        """Request a vulnerability scan from SVA"""
        
        # Check health first
        if not self.check_sva_health():
            return {"error": "SVA agent is not available"}
        
        # Prepare request
        task_request = {
            "message_id": str(uuid.uuid4()),
            "sender": "supervisor",
            "recipient": "sva_agent",
            "type": "task_assignment",
            "task": {
                "action": "perform_scan",
                "target": "local",
                "applications": applications or [],
                "scan_type": scan_type
            },
            "timestamp": datetime.now().isoformat()
        }
        
        # Send request
        try:
            response = requests.post(
                f"{self.sva_url}/execute",
                json=task_request,
                timeout=60
            )
            return response.json()
        except Exception as e:
            return {"error": f"Failed to communicate with SVA: {str(e)}"}
    
    def process_scan_results(self, sva_response):
        """Process SVA response for user"""
        if sva_response.get("status") != "SUCCESS":
            return f"Scan failed: {sva_response.get('error', 'Unknown error')}"
        
        results = sva_response["results"]
        
        # Format for user
        message = f"""
        Security Scan Complete!
        
        Total Vulnerabilities: {results['total_vulnerabilities']}
        - Critical: {results['critical']}
        - High: {results['high']}
        - Medium: {results['medium']}
        - Low: {results['low']}
        
        Detailed Reports:
        - JSON: {results['report_json_url']}
        - HTML: {results['report_html_url']}
        
        Scan Duration: {results['duration_seconds']}s
        From Cache: {results['from_cache']}
        """
        
        return message

# Usage
supervisor = SupervisorAgent()
response = supervisor.request_vulnerability_scan(
    applications=["python", "chrome"],
    scan_type="full"
)
print(supervisor.process_scan_results(response))
```

---

## 📋 What Supervisor Must Accept

### **✅ Required:**

1. **Health Check Response:**
   - Must handle `GET /health` for availability checking
   - Expected: `200 OK` with JSON

2. **Task Completion:**
   - Must accept `completion_report` type
   - Must handle both `SUCCESS` and `FAILED` statuses
   - Must correlate `related_message_id` with original request

3. **Result Fields:**
   - Must parse `results` object
   - Must handle `total_vulnerabilities` count
   - Must extract severity counts (critical, high, medium, low)
   - Must store/display report URLs

4. **Timing:**
   - Must allow 5-60 seconds for scan completion
   - Quick scans: ~5-10 seconds
   - Full scans: ~15-30 seconds

### **⚠️ Optional But Recommended:**

1. **Cache Awareness:**
   - Check `from_cache` field
   - Cached responses are instant (<1s)
   - Fresh scans take longer

2. **Not Installed Handling:**
   - Check `not_installed` array
   - Inform user if requested apps weren't found

3. **Demo Data Awareness:**
   - Check `demo_apps` array
   - These apps use simulated vulnerability data

---

## 🚨 Error Handling

### **Supervisor Should Handle:**

1. **Network Errors:**
   - Timeout (scan > 60 seconds)
   - Connection refused (SVA not running)
   - DNS resolution (wrong URL)

2. **Response Errors:**
   - `status: "FAILED"` in response
   - Missing required fields
   - Invalid JSON

3. **Application Errors:**
   - `not_installed` list (apps not found)
   - Empty `applications_scanned` (nothing to scan)

### **Example Error Response:**
```json
{
  "message_id": "error-response-001",
  "sender": "sva_agent",
  "recipient": "supervisor",
  "type": "completion_report",
  "related_message_id": "original-id",
  "status": "FAILED",
  "error": "Invalid scan type specified. Must be 'quick' or 'full'",
  "timestamp": "2025-11-28T12:00:00Z"
}
```

---

## 📊 Report Access

Reports are generated and accessible via HTTP:

### **JSON Report:**
```
URL: {report_json_url}
Format: application/json
Use: Machine-readable, for further processing
```

### **HTML Report:**
```
URL: {report_html_url}
Format: text/html
Use: Human-readable, for display to users
```

Both reports contain:
- Complete vulnerability list
- CVE IDs and descriptions
- CVSS scores and severity
- Affected software and versions
- Remediation recommendations

---

## 🔒 Security Considerations

1. **No Authentication Required** (assumes trusted Supervisor)
2. **Reports are Public** (anyone with URL can access)
3. **No Sensitive Data** in responses (only CVE info)
4. **Rate Limiting** via NVD API (automatic fallback)

---

## 📞 Contact Information

**GitHub Repository:**
https://github.com/saymi313/Security-Vulnerability-Agent

**Agent Developer:**
[Your Name/Team]

**For Issues:**
- Check agent health first (`GET /health`)
- Review request format matches specification
- Check timeout settings (allow 60s)

---

## ✅ Integration Checklist for Supervisor

- [ ] Can make HTTP requests to SVA endpoints
- [ ] Implements health check before sending tasks
- [ ] Sends properly formatted JSON requests
- [ ] Handles both SUCCESS and FAILED responses
- [ ] Parses results object correctly
- [ ] Displays vulnerability counts to user
- [ ] Provides links to detailed reports
- [ ] Handles timeouts (60s max)
- [ ] Correlates responses with requests (message_id)
- [ ] Handles not_installed apps gracefully

---

**🎉 Ready to Integrate!**

Your Supervisor Agent now has everything needed to integrate with the Security Vulnerability Agent!

