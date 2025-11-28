# 🧪 Production Testing Guide

## Testing Your Deployed Agent

**Production URL:** https://security-vulnerability-agent.onrender.com

---

## ✅ **Quick Verification (5 Minutes)**

### **Test 1: Health Check** ✅

```bash
curl https://security-vulnerability-agent.onrender.com/health
```

**Expected:**
```json
{
  "status": "SVA is up and ready",
  "agent": "sva_agent",
  "timestamp": "2025-11-28T..."
}
```

---

### **Test 2: Agent Info** ✅

```bash
curl https://security-vulnerability-agent.onrender.com/
```

**Expected:**
```json
{
  "agent": "sva_agent",
  "name": "Security Vulnerability Agent",
  "status": "operational",
  "endpoints": {
    "health": "/health",
    "execute": "/execute",
    "reports_list": "/reports/list",
    "frontend": "/frontend"
  }
}
```

---

### **Test 3: Frontend UI** ✅

**Open in Browser:**
```
https://security-vulnerability-agent.onrender.com/frontend
```

**Expected:**
- Web control panel loads
- All buttons visible
- Console output area present

**Try:**
1. Click "💚 Health Check" button
2. See green success message
3. ✅ Frontend working!

---

### **Test 4: Quick Scan via Frontend** ✅

**Steps:**
1. Open: https://security-vulnerability-agent.onrender.com/frontend
2. Click "⚡ Quick Scan (3 apps)" button
3. Wait 5-10 seconds
4. See results with vulnerability counts

**Expected Output:**
```
⚡ Starting Quick Scan (3 apps)...
Scan completed successfully!

Results:
   Summary: X vulnerabilities found
   Total Vulnerabilities: X
   Critical: X
   High: X
   Medium: X
   Low: X
   
Reports:
   HTML: https://security-vulnerability-agent.onrender.com/reports/scan-xxx.html
   JSON: https://security-vulnerability-agent.onrender.com/reports/scan-xxx.json
```

---

### **Test 5: Execute API** ✅

```bash
curl -X POST https://security-vulnerability-agent.onrender.com/execute \
  -H "Content-Type: application/json" \
  -d '{
    "message_id": "test-prod-001",
    "sender": "supervisor",
    "recipient": "sva_agent",
    "type": "task_assignment",
    "task": {
      "action": "perform_scan",
      "target": "local",
      "scan_type": "quick"
    },
    "timestamp": "2025-11-28T12:00:00Z"
  }'
```

**Expected:**
```json
{
  "status": "SUCCESS",
  "results": {
    "total_vulnerabilities": X,
    "report_html_url": "https://security-vulnerability-agent.onrender.com/reports/scan-xxx.html",
    "report_json_url": "https://security-vulnerability-agent.onrender.com/reports/scan-xxx.json"
  }
}
```

**Note:** URLs should use `https://security-vulnerability-agent.onrender.com` NOT `http://localhost:8000`

---

### **Test 6: Reports List** ✅

```bash
curl https://security-vulnerability-agent.onrender.com/reports/list
```

**Expected:**
```json
{
  "agent": "sva_agent",
  "reports": {
    "json_reports": ["scan-xxx.json"],
    "html_reports": ["scan-xxx.html"],
    "total_reports": 2
  }
}
```

---

### **Test 7: Cache Statistics** ✅

```bash
curl https://security-vulnerability-agent.onrender.com/cache/stats
```

**Expected:**
```json
{
  "agent": "sva_agent",
  "cache_stats": {
    "total_entries": X,
    "cache_file": "ltm/cache.json",
    "oldest_entry": "...",
    "newest_entry": "..."
  }
}
```

---

## 🎮 **Frontend Button Tests**

Open: https://security-vulnerability-agent.onrender.com/frontend

### **Quick Scans Section:**

| Button | Expected Behavior | Status |
|--------|-------------------|--------|
| **🔍 Auto-Detect Scan** | Scans system (30-60s on Render), shows results | Test ✅ |
| **⚡ Quick Scan (3 apps)** | Fast scan (5-10s), shows 3 apps | Test ✅ |
| **📊 Full Scan (10+ apps)** | Complete scan (15-30s), all apps | Test ✅ |
| **🔥 Critical Apps Only** | Scans high-risk apps | Test ✅ |

### **System Actions:**

| Button | Expected Behavior | Status |
|--------|-------------------|--------|
| **💚 Health Check** | Shows green status message | Test ✅ |
| **📊 Cache Statistics** | Displays cache info | Test ✅ |
| **🧹 Clean Up Old Cache** | Removes entries > 7 days | Test ✅ |
| **🗑️ Clear ALL Cache** | Clears all cache (with confirmation) | Test ✅ |
| **📄 View Reports** | Lists all reports | Test ✅ |

### **Custom Scan:**

1. Select apps (checkboxes)
2. Choose scan type
3. Click "🚀 Run Custom Scan"
4. See results

**Test with:**
- Python ✅ (installed)
- PHP ❌ (not installed - should skip)
- Chrome ✅ (might be installed)

---

## ⚠️ **Important: First Request After Sleep**

On Render's free tier:
- Service sleeps after 15 minutes of inactivity
- **First request after sleep:** 30-60 seconds (waking up)
- **Subsequent requests:** Normal speed

**If testing fails:**
1. Wait 30-60 seconds
2. Try again
3. Should work!

---

## 🔧 **Troubleshooting Production**

### **Problem: 404 on /reports**

**What you saw:**
```
GET /reports
→ {"detail": "Not Found"}
```

**Why:**
- `/reports` without a filename returns 404
- This is expected behavior for static file serving

**Solution:**
- Use `/reports/list` to list reports
- Use `/reports/{filename}` to access specific report

**Correct URLs:**
```
✅ /reports/list              (lists all reports)
✅ /reports/scan-xxx.json     (specific report)
✅ /reports/scan-xxx.html     (specific report)
❌ /reports                   (returns 404 - no index)
❌ /execute                   (GET not allowed, use POST)
```

---

### **Problem: Endpoints Not Working**

**Solution:**
1. Wait for auto-deploy to complete (2-5 min after git push)
2. Check Render dashboard for deployment status
3. View logs for errors
4. Try again

**Monitor:**
https://dashboard.render.com → sva-agent → Logs

---

### **Problem: URLs Show localhost**

**If report URLs still show `http://localhost:8000`:**

**Solution:**
- Wait for Render auto-deploy to finish
- Latest code uses dynamic URLs
- Check git push was successful
- Verify Render deployed latest commit

---

## 📊 **Testing Checklist**

### **API Endpoints:**
- [ ] GET `/` - Agent info
- [ ] GET `/health` - Health check
- [ ] POST `/execute` - Scan execution
- [ ] GET `/reports/list` - List reports
- [ ] GET `/reports/{file}` - Access report
- [ ] GET `/cache/stats` - Cache statistics
- [ ] POST `/cache/cleanup` - Clean old cache
- [ ] POST `/cache/clear` - Clear all cache
- [ ] GET `/frontend` - Web UI

### **Frontend Buttons:**
- [ ] Health Check button
- [ ] Auto-Detect Scan button
- [ ] Quick Scan button
- [ ] Full Scan button
- [ ] Critical Apps button
- [ ] Custom Scan button
- [ ] Cache Stats button
- [ ] Clean Up Cache button
- [ ] Clear All Cache button
- [ ] View Reports button

### **Functionality:**
- [ ] Scan completes successfully
- [ ] Results displayed correctly
- [ ] Reports generated
- [ ] Report URLs are correct (production domain)
- [ ] Cache working (second scan instant)
- [ ] Not installed apps shown correctly

---

## 🎯 **Quick Test Script**

Save as `test_production.py`:

```python
import requests

BASE = "https://security-vulnerability-agent.onrender.com"

print("Testing Production Deployment...")
print("="*60)

# Test 1: Health
print("\n1. Health Check...")
r = requests.get(f"{BASE}/health")
print(f"   Status: {r.status_code}")
print(f"   Response: {r.json()}")

# Test 2: Execute
print("\n2. Execute Scan...")
r = requests.post(f"{BASE}/execute", json={
    "message_id": "test-001",
    "sender": "test",
    "recipient": "sva_agent",
    "type": "task_assignment",
    "task": {
        "action": "perform_scan",
        "target": "local",
        "scan_type": "quick"
    },
    "timestamp": "2025-11-28T12:00:00Z"
})
result = r.json()
print(f"   Status: {result.get('status')}")
print(f"   Total Vulns: {result.get('results', {}).get('total_vulnerabilities')}")
print(f"   HTML Report: {result.get('results', {}).get('report_html_url')}")

# Verify URLs use production domain
html_url = result.get('results', {}).get('report_html_url', '')
if 'security-vulnerability-agent.onrender.com' in html_url:
    print("   ✅ URLs use production domain!")
else:
    print(f"   ❌ URLs still use localhost: {html_url}")

print("\n" + "="*60)
print("Production test complete!")
```

Run:
```bash
python test_production.py
```

---

## 🌐 **Works on Both Localhost and Production**

### **Code Changes Made:**

✅ **Dynamic Base URL Detection:**
```python
# In main.py
base_url = f"{request.url.scheme}://{request.url.netloc}"
```

**This automatically detects:**
- `http://localhost:8000` when running locally
- `https://security-vulnerability-agent.onrender.com` when on Render

✅ **Frontend Auto-Detection:**
```javascript
// In frontend.html
const API_URL = window.location.origin;
```

**This automatically uses:**
- `http://localhost:8000` when opened locally
- `https://security-vulnerability-agent.onrender.com` when opened on Render

---

## 🎯 **Summary**

**Your agent now:**
- ✅ Works on localhost
- ✅ Works on production
- ✅ Uses correct URLs automatically
- ✅ Frontend works everywhere
- ✅ All buttons functional
- ✅ Ready for testing and integration

**Production Status:** 🟢 **LIVE AND OPERATIONAL**

**GitHub:** https://github.com/saymi313/Security-Vulnerability-Agent

**Production:** https://security-vulnerability-agent.onrender.com

---

**Test it now via the frontend!** 🚀

