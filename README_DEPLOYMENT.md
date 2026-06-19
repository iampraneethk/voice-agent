# Voice Agents 500ms - Complete Deployment Guide

## 🎯 What You're Getting
- FastAPI backend for voice processing
- <500ms latency target (STT → Agent → TTS)
- Ready to deploy on Railway
- WebSocket support for real-time streaming
- REST API endpoints for testing

---

## 📦 STEP 1: Set Up GitHub Repository

### 1.1 Create repo on GitHub
```bash
# Go to github.com → New repository
# Name: voice-agents-500ms
# Public (for easy deployment)
# Initialize with README
```

### 1.2 Clone and set up locally
```bash
git clone https://github.com/YOUR_USERNAME/voice-agents-500ms.git
cd voice-agents-500ms
```

### 1.3 Create folder structure
```bash
mkdir backend
cd backend
# Move these files here:
# - app.py
# - requirements.txt
# - Dockerfile
# - .env.example
```

### 1.4 Create .gitignore
```bash
cat > .gitignore << EOF
__pycache__/
*.py[cod]
*$py.class
*.so
.env
.env.local
.venv/
env/
venv/
.DS_Store
*.log
.idea/
.vscode/
EOF
```

### 1.5 Push to GitHub
```bash
git add .
git commit -m "Initial commit: Voice agent backend"
git push origin main
```

---

## 🚀 STEP 2: Deploy to Railway (5 minutes)

### 2.1 Create Railway account
1. Go to **railway.app**
2. Sign up with GitHub (fastest)
3. Authorize the connection

### 2.2 Create new project
1. Click **New Project**
2. Select **Deploy from GitHub repo**
3. Authorize Railway to access your repos
4. Select `voice-agents-500ms`

### 2.3 Configure deployment
1. Railway auto-detects Python/FastAPI ✓
2. Click **Add Variables** (top right)
3. Add your environment variables:
   - `OPENAI_API_KEY`: your-key-here
   - `ENV`: production

### 2.4 Deploy
1. Click **Deploy**
2. Wait ~2-3 minutes
3. You'll get a live URL: `https://your-project-xyz.railway.app`

### 2.5 Test your API
```bash
# Health check
curl https://your-project-xyz.railway.app/health

# Test text-only endpoint
curl -X POST https://your-project-xyz.railway.app/voice/text-only \
  -H "Content-Type: application/json" \
  -d '{"text":"What is the weather?"}'
```

✅ **You're live!**

---

## 🔄 STEP 3: Set Up Auto-Deployment

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Railway

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy to Railway
        uses: railway-app/deploy-action@v1
        with:
          token: ${{ secrets.RAILWAY_TOKEN }}
          service: voice-agent-backend
```

**To enable auto-deploy:**
1. Go to railway.app → Project Settings
2. Copy your **RAILWAY_TOKEN**
3. Go to GitHub repo → Settings → Secrets
4. Add new secret: `RAILWAY_TOKEN`

Now every push to `main` auto-deploys! 🎉

---

## 📱 STEP 4: Test Your API

### Option A: Using Postman
1. Import these endpoints:
   - `POST /health`
   - `POST /voice/text-only`
   - `POST /voice/process` (with audio file)

### Option B: Using cURL

**Text-only test:**
```bash
curl -X POST https://your-project.railway.app/voice/text-only \
  -H "Content-Type: application/json" \
  -d '{"text":"Tell me a joke"}' | jq
```

**Voice file test:**
```bash
curl -X POST https://your-project.railway.app/voice/process \
  -F "file=@your-audio.wav"
```

### Option C: Using Python
```python
import requests

url = "https://your-project.railway.app/voice/text-only"
response = requests.post(url, json={"text": "What's 2+2?"})
print(response.json())
```

---

## ⚡ Performance Optimization Tips

### Reduce 500ms latency:
1. **Use `gpt-4o-mini`** instead of `gpt-4o` (faster)
2. **Use `tts-1`** (already configured - lowest latency)
3. **Stream responses** via WebSocket
4. **Cache agent responses** for repeated queries
5. **Use Railway's nearest region** in settings

### Monitoring latency:
- Every response returns `latency_ms`
- Check Railway logs for bottlenecks
- Profile STT, Agent, TTS separately

---

## 🔧 STEP 5: Next Integrations

Once basic deployment works:

### Add WebSocket streaming (real-time)
- Client: Send audio chunks
- Server: Respond with partial text + latency

### Add database (PostgreSQL on Railway)
- Store conversation history
- Track latency metrics
- Build analytics

### Add frontend (Next.js on Vercel)
- Web UI for voice recording
- WebSocket client
- Deployment: Push to Vercel

---

## 📋 Troubleshooting

| Issue | Solution |
|-------|----------|
| 502 Bad Gateway | Check Railway logs, ensure OPENAI_API_KEY set |
| Timeout (>500ms) | Reduce model complexity, check API quotas |
| CORS errors | Already configured with `allow_origins=["*"]` |
| Audio format errors | Ensure WAV or MP3 files, <10MB |

---

## 🎯 Success Criteria

✅ Health check: `GET /health` → 200 OK
✅ Text endpoint works: `POST /voice/text-only` → <200ms
✅ Full pipeline: `POST /voice/process` → <500ms
✅ Auto-deploy on git push
✅ Live API URL shared

---

## 📈 What's Next?

1. **Build frontend** (Next.js on Vercel)
2. **Deploy other projects** (eval harness, multi-agent orchestrator)
3. **Optimize latency** (caching, streaming, load testing)
4. **Monitor & scale** (Railway's advanced features)

---

## 🆘 Quick Support

- **Railway docs**: docs.railway.app
- **FastAPI docs**: fastapi.tiangolo.com
- **OpenAI API**: platform.openai.com/docs

Happy shipping! 🚀
