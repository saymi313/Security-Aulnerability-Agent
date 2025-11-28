# Production Deployment - Quick Test Guide

## Live URL
🌐 **https://security-vulnerability-agent.onrender.com/**

## ✅ Working Endpoints

### 1. Root Endpoint (GET)
```bash
curl https://security-vulnerability-agent.onrender.com/
```
**Expected:** Agent information JSON

### 2. Health Check (GET)
```bash
curl https://security-vulnerability-agent.onrender.com/health
```
**Expected:** Status: "SVA is up and ready"

### 3. Frontend (GET) - Use Your Browser
```
https://security-vulnerability-agent.onrender.com/frontend
```
**Expected:** HTML control panel with all buttons

### 4. Execute Task (POST) ⚠️ Requires POST with JSON
```bash
curl -X POST https://security-vulnerability-agent.onrender.com/execute \
  -H "Content-Type: application/json" \
  -d '{
    "message_id": "test-123",
    "sender": "supervisor",
    "recipient": "sva_agent",
    "type": "task_assignment",
    "task": {
      "action": "perform_scan",
      "target": "local",
      "applications": ["python", "nginx"],
      "scan_type": "quick"
    },
    "timestamp": "2025-11-28T10:00:00Z"
  }'
```

### 5. Reports List (GET)
```bash
curl https://security-vulnerability-agent.onrender.com/reports/list
```
**Expected:** JSON array of available reports

---

## ❌ Why You Got "Method Not Allowed"

When you typed `https://security-vulnerability-agent.onrender.com/execute` in your browser, you were sending a **GET** request.

The `/execute` endpoint **only accepts POST requests** with JSON data, as per the Supervisor Agent integration specification.

---

## 🎯 How to Test the Deployed Agent

### Option 1: Use the Frontend (EASIEST) ✅
1. Open: **https://security-vulnerability-agent.onrender.com/frontend**
2. Click any of the scan buttons (Quick Scan, Full Scan, Custom Scan)
3. View results and reports directly in the browser

### Option 2: Use curl (Terminal)
```bash
# Quick test - Python scan
curl -X POST https://security-vulnerability-agent.onrender.com/execute \
  -H "Content-Type: application/json" \
  -d '{"message_id":"test-1","sender":"supervisor","recipient":"sva_agent","type":"task_assignment","task":{"action":"perform_scan","target":"local","applications":["python"],"scan_type":"quick"},"timestamp":"2025-11-28T10:00:00Z"}'
```

### Option 3: Use PowerShell
```powershell
$headers = @{
    "Content-Type" = "application/json"
}

$body = @{
    message_id = "test-123"
    sender = "supervisor"
    recipient = "sva_agent"
    type = "task_assignment"
    task = @{
        action = "perform_scan"
        target = "local"
        applications = @("python", "nginx")
        scan_type = "quick"
    }
    timestamp = (Get-Date -Format "yyyy-MM-ddTHH:mm:ssZ")
} | ConvertTo-Json

Invoke-RestMethod -Uri "https://security-vulnerability-agent.onrender.com/execute" -Method Post -Headers $headers -Body $body
```

### Option 4: Use Python requests
```python
import requests
from datetime import datetime

url = "https://security-vulnerability-agent.onrender.com/execute"
payload = {
    "message_id": "test-123",
    "sender": "supervisor",
    "recipient": "sva_agent",
    "type": "task_assignment",
    "task": {
        "action": "perform_scan",
        "target": "local",
        "applications": ["python", "nginx"],
        "scan_type": "quick"
    },
    "timestamp": datetime.utcnow().isoformat() + "Z"
}

response = requests.post(url, json=payload)
print(response.json())
```

---

## 🔗 All Working URLs

| Endpoint | Method | URL | Access |
|----------|--------|-----|--------|
| Root | GET | https://security-vulnerability-agent.onrender.com/ | Browser ✅ |
| Health | GET | https://security-vulnerability-agent.onrender.com/health | Browser ✅ |
| Frontend | GET | https://security-vulnerability-agent.onrender.com/frontend | Browser ✅ |
| Execute | POST | https://security-vulnerability-agent.onrender.com/execute | curl/code ⚠️ |
| Reports List | GET | https://security-vulnerability-agent.onrender.com/reports/list | Browser ✅ |
| Reports Files | GET | https://security-vulnerability-agent.onrender.com/reports/{filename} | Browser ✅ |

---

## ✅ Verification Checklist

- [ ] Root endpoint returns agent info: https://security-vulnerability-agent.onrender.com/
- [ ] Health check returns "operational": https://security-vulnerability-agent.onrender.com/health
- [ ] Frontend loads with all buttons: https://security-vulnerability-agent.onrender.com/frontend
- [ ] Quick Scan button works on frontend
- [ ] Full Scan button works on frontend
- [ ] Custom Scan works on frontend
- [ ] Reports show correct deployed URLs (not localhost)
- [ ] View Reports button lists available reports
- [ ] Cache Stats button works

---

## 🚨 Important Notes

1. **Browser URL Bar = GET Request**: Typing URLs in the browser sends GET requests
2. **Frontend Uses POST Internally**: The frontend buttons use JavaScript to send proper POST requests
3. **Supervisor Integration**: The Supervisor Agent should send POST requests to `/execute` with the proper JSON format
4. **Reports**: All report URLs in scan results will automatically use the deployed domain

---

## 📝 For Your Professor/Demo

**Recommended Approach:**
1. Show the frontend: https://security-vulnerability-agent.onrender.com/frontend
2. Click "Quick Scan with Python" to demonstrate
3. Show the generated HTML report (beautiful, professional output)
4. Show cache statistics to demonstrate LTM

This proves:
- ✅ Cloud deployment works
- ✅ Real system scanning works
- ✅ NVD API integration works
- ✅ Report generation works
- ✅ Long-Term Memory works
- ✅ Professional UI/UX

---

## 🐛 Troubleshooting

### "Method Not Allowed" on /execute
- **Cause:** Using GET request instead of POST
- **Fix:** Use the frontend, curl, or POST request tool

### Reports show localhost URLs
- **Fix:** Already fixed! Now uses dynamic URLs based on deployment

### Frontend shows localhost API
- **Fix:** Already fixed! Now uses `window.location.origin`

---

**Last Updated:** 2025-11-28
**Status:** ✅ Fully Operational
**Deployment:** Render.com

