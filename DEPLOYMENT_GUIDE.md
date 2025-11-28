# 🚀 Deploy SVA to Render.com - Step by Step

## Complete Deployment Guide for Security Vulnerability Agent

---

## 📋 Prerequisites

- ✅ GitHub account
- ✅ Render.com account (free tier works!)
- ✅ Your code pushed to GitHub (already done ✅)
- ✅ `render.yaml` file in repository (already present ✅)

---

## 🎯 Step-by-Step Deployment

### **Step 1: Create Render Account**

1. Go to **https://render.com**
2. Click **"Get Started for Free"**
3. Sign up with:
   - GitHub account (recommended) ✅
   - Or Email
4. Verify your email if needed

**Screenshot locations to click:**
```
render.com → "Get Started" → "Sign Up with GitHub"
```

---

### **Step 2: Connect Your GitHub Repository**

1. **Login to Render Dashboard**
   - URL: https://dashboard.render.com

2. **Click "New +"** (top right corner)
   - Select **"Web Service"**

3. **Connect GitHub Repository**
   - Click **"Connect account"** if first time
   - Authorize Render to access your GitHub
   - Search for: `Security-Vulnerability-Agent`
   - Click **"Connect"** next to your repository

**What to look for:**
```
Dashboard → New + → Web Service → Connect GitHub
→ Search: Security-Vulnerability-Agent → Connect
```

---

### **Step 3: Configure Web Service**

Render will **auto-detect** your `render.yaml` file!

**If prompted, enter these settings:**

| Setting | Value |
|---------|-------|
| **Name** | `sva-agent` (or your preferred name) |
| **Region** | `Oregon (US West)` or closest to you |
| **Branch** | `main` |
| **Root Directory** | Leave blank (or `.`) |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| **Plan** | `Free` |

**Auto-detection will use `render.yaml`:**
```yaml
services:
  - type: web
    name: sva-agent
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0 --port $PORT
```

**✅ Render reads this automatically!**

---

### **Step 4: Environment Variables (Optional)**

If you want to set custom environment variables:

1. Scroll to **"Environment Variables"** section
2. Click **"Add Environment Variable"**

**Recommended Variables:**

| Key | Value | Required? |
|-----|-------|-----------|
| `PORT` | (Auto-set by Render) | ✅ Yes (automatic) |
| `BASE_URL` | `https://your-app.onrender.com` | ❌ Optional |
| `PYTHON_VERSION` | `3.11.0` | ❌ Optional |

**Note:** `PORT` is automatically set by Render. You don't need to add it!

---

### **Step 5: Create Web Service**

1. **Review settings**
2. Click **"Create Web Service"** (blue button at bottom)
3. Wait for deployment to start

**What happens:**
```
Render will now:
1. Clone your GitHub repository
2. Install Python dependencies (pip install -r requirements.txt)
3. Start your application (uvicorn main:app)
4. Assign a public URL
```

**This takes 2-5 minutes!**

---

### **Step 6: Monitor Deployment**

You'll see the **Build & Deploy** logs in real-time:

**Expected logs:**
```bash
==> Cloning from https://github.com/saymi313/Security-Vulnerability-Agent...
==> Checking out commit 802407e...
==> Running build command: pip install -r requirements.txt
    Collecting fastapi
    Collecting uvicorn
    ...
    Successfully installed fastapi-0.122.0 uvicorn-0.38.0
==> Build successful!
==> Starting service with 'uvicorn main:app --host 0.0.0.0 --port $PORT'
    INFO:     Started server process
    INFO:     Waiting for application startup
    INFO:     Application startup complete
    INFO:     Uvicorn running on http://0.0.0.0:10000
==> Your service is live 🎉
```

**Status indicators:**
- 🟡 **Yellow dot** = Building
- 🟢 **Green dot** = Live
- 🔴 **Red dot** = Failed (check logs)

---

### **Step 7: Get Your Public URL**

Once deployed (green dot), you'll see:

```
Your service is live at:
https://sva-agent-xxxx.onrender.com
```

**Where `xxxx` is a random string Render assigns.**

**Copy this URL!** You'll need it for:
- Testing
- Sharing with Supervisor team
- Integration

---

### **Step 8: Test Your Deployment**

**Test 1: Health Check**

Open in browser or use curl:
```bash
curl https://sva-agent-xxxx.onrender.com/health
```

**Expected response:**
```json
{
  "status": "SVA is up and ready",
  "agent": "sva_agent",
  "timestamp": "2025-11-28T12:00:00.123456"
}
```

**Test 2: Frontend**

Open in browser:
```
https://sva-agent-xxxx.onrender.com/frontend
```

You should see the web control panel!

**Test 3: API Scan (using curl or Postman)**

```bash
curl -X POST https://sva-agent-xxxx.onrender.com/execute \
  -H "Content-Type: application/json" \
  -d '{
    "message_id": "test-001",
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

**Expected:** JSON response with vulnerability results!

---

## 🎯 Post-Deployment Steps

### **Step 9: Update GitHub README**

Add your live URL to the README:

```markdown
## Live Deployment

🌐 **Production URL:** https://sva-agent-xxxx.onrender.com

**Endpoints:**
- Health: https://sva-agent-xxxx.onrender.com/health
- Execute: https://sva-agent-xxxx.onrender.com/execute
- Frontend: https://sva-agent-xxxx.onrender.com/frontend
```

Commit and push:
```bash
git add README.md
git commit -m "Add production URL to README"
git push origin main
```

---

### **Step 10: Share with Supervisor Team**

Send them:

**Email:**
```
Subject: SVA Agent Deployed - Ready for Integration

Hi Team,

The Security Vulnerability Agent is now deployed and live!

🌐 PRODUCTION URL:
https://sva-agent-xxxx.onrender.com

📡 ENDPOINTS:
- Health Check: https://sva-agent-xxxx.onrender.com/health
- Execute Task: https://sva-agent-xxxx.onrender.com/execute

📚 DOCUMENTATION:
- GitHub: https://github.com/saymi313/Security-Vulnerability-Agent
- Integration Guide: See SUPERVISOR_INTEGRATION.md
- Quick Reference: See QUICK_REFERENCE.md

✅ STATUS: Live and ready for integration

Test the health endpoint to verify!

Best regards,
[Your Name]
```

---

## ⚙️ Render Dashboard Features

### **Monitor Your Service:**

1. **Logs** - View real-time application logs
2. **Metrics** - CPU, Memory, Bandwidth usage
3. **Events** - Deployment history
4. **Settings** - Update configuration

**Access:** https://dashboard.render.com → Your Service

---

### **Free Tier Limits:**

| Resource | Free Tier Limit |
|----------|----------------|
| **Instances** | 750 hours/month |
| **Bandwidth** | 100 GB/month |
| **Build Minutes** | Unlimited |
| **Sleep** | After 15 min inactivity |
| **Wake** | Automatic on request |
| **Cost** | $0 (Free!) |

**Important:**
- ⚠️ Service **sleeps after 15 minutes** of inactivity
- ⚠️ **First request** after sleep takes ~30-60 seconds to wake
- ⚠️ Subsequent requests are instant
- ✅ Perfect for development and demos!

---

## 🔄 Auto-Deploy on Git Push

**Render automatically deploys when you push to GitHub!**

**Workflow:**
```
1. Make code changes locally
   ↓
2. git add .
   ↓
3. git commit -m "Update feature"
   ↓
4. git push origin main
   ↓
5. Render detects push
   ↓
6. Auto-deploys new version (2-5 minutes)
   ↓
7. Service updates automatically!
```

**Monitor:** Dashboard → Logs (watch auto-deploy)

---

## 📊 Render Dashboard Navigation

### **Main Dashboard:**
```
https://dashboard.render.com
↓
Your Services:
  - sva-agent (Web Service) [Green dot = Live]
```

### **Service Details:**
```
Click on "sva-agent"
↓
Tabs:
  - Logs       ← View application output
  - Metrics    ← CPU/Memory graphs
  - Events     ← Deployment history
  - Settings   ← Change configuration
  - Environment ← Manage env variables
```

---

## 🚨 Troubleshooting

### **Problem 1: Build Failed**

**Symptoms:**
```
Build failed: ERROR: Could not find a version that satisfies...
```

**Solution:**
1. Check `requirements.txt` is in repository root
2. Verify all package names are correct
3. Check Render logs for specific error
4. Push fix to GitHub (auto-redeploys)

---

### **Problem 2: Service Won't Start**

**Symptoms:**
```
Application failed to respond on port...
```

**Solution:**
1. Check `startCommand` uses `$PORT` variable:
   ```
   uvicorn main:app --host 0.0.0.0 --port $PORT
   ```
2. Ensure `main.py` has correct FastAPI app name
3. Review startup logs for errors

---

### **Problem 3: 503 Service Unavailable**

**Symptoms:**
- URL returns 503 error
- Service shows as "Starting"

**Solution:**
- Service is still building/starting
- Wait 2-5 minutes
- Check deployment logs
- If stuck, click "Manual Deploy" → "Deploy latest commit"

---

### **Problem 4: Service Sleeping**

**Symptoms:**
- First request takes 30+ seconds
- "Service is spinning up" message

**Solution:**
- This is **normal** on free tier!
- Service sleeps after 15 min inactivity
- Wakes automatically on first request
- To prevent: Upgrade to paid plan ($7/month)

---

### **Problem 5: Reports Not Persisting**

**Symptoms:**
- Generated reports disappear after redeploy

**Solution:**
- Render free tier has **ephemeral storage**
- Files are lost on redeploy
- For persistent storage:
  - Use Render Disk (paid)
  - Or external storage (AWS S3, etc.)
  - For now: Reports work but clear on redeploy

---

## 🎯 Deployment Checklist

- [ ] Created Render account
- [ ] Connected GitHub repository
- [ ] Configured web service
- [ ] Clicked "Create Web Service"
- [ ] Waited for deployment (2-5 min)
- [ ] Got public URL
- [ ] Tested health endpoint
- [ ] Tested frontend
- [ ] Tested API scan
- [ ] Updated README with live URL
- [ ] Shared URL with Supervisor team
- [ ] Tested auto-deploy (push to GitHub)

---

## 📱 Quick Commands

**View Logs:**
```bash
# Visit Render Dashboard
https://dashboard.render.com
→ Your Service → Logs
```

**Manual Deploy:**
```
Dashboard → Your Service → Manual Deploy → Deploy latest commit
```

**Update Environment Variables:**
```
Dashboard → Your Service → Environment → Add Variable
```

**Restart Service:**
```
Dashboard → Your Service → Manual Deploy → Clear build cache & deploy
```

---

## 💡 Pro Tips

### **Tip 1: Custom Domain (Optional)**

Render allows custom domains even on free tier!

```
Dashboard → Your Service → Settings → Custom Domain
→ Add: yourdomain.com
→ Update DNS records as instructed
```

### **Tip 2: Monitor Uptime**

Use external monitoring:
- **UptimeRobot** (free): https://uptimerobot.com
- Ping your `/health` endpoint every 5 minutes
- Get alerts if service goes down

### **Tip 3: Keep Service Awake**

To prevent sleeping (free tier):
- Use cron job to ping every 10 minutes
- Or use **Koyeb/Cron-job.org** (free services)

```bash
# Cron job (runs every 10 minutes)
*/10 * * * * curl https://sva-agent-xxxx.onrender.com/health
```

### **Tip 4: Environment-Specific Settings**

Use environment variables for different configs:

```python
# In main.py
import os

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")
DEBUG = os.getenv("DEBUG", "false").lower() == "true"
```

---

## 🔗 Useful Links

**Render Documentation:**
- https://render.com/docs
- https://render.com/docs/web-services
- https://render.com/docs/deploys

**Render Status:**
- https://status.render.com

**Support:**
- https://community.render.com

---

## ✅ Success!

**Your agent is now deployed and accessible worldwide!** 🌍

**Public URL:** `https://sva-agent-xxxx.onrender.com`

**Next Steps:**
1. Share URL with Supervisor team
2. Test all endpoints
3. Monitor deployment logs
4. Celebrate! 🎉

---

## 📊 Quick Reference

**Dashboard:** https://dashboard.render.com

**Your Service:** `sva-agent`

**Endpoints:**
```
Health:   GET  /health
Execute:  POST /execute
Frontend: GET  /frontend
```

**Auto-Deploy:** Push to GitHub → Automatic deployment

**Cost:** $0 (Free tier)

**Status:** 🟢 Live

---

**🎉 Congratulations! Your SVA is now deployed to production!** 🚀

