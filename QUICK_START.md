# Quick Start Guide 🚀

Get DACH Trends Dashboard running in 5 minutes!

## Prerequisites

- Python 3.9+
- Node.js 18+
- API keys (see below)

## 1. Install Dependencies (2 minutes)

```bash
# Backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r backend/requirements.txt

# Frontend
cd frontend && npm install && cd ..
```

## 2. Configure API Keys (2 minutes)

Create or edit `.env` file with your API keys:

```env
# 🔑 Required API Keys (get from respective services):
GROQ_API_KEY=your_groq_api_key_here
TWITTER_BEARER_TOKEN=your_twitter_bearer_token_here
REDDIT_CLIENT_ID=your_reddit_client_id_here
REDDIT_CLIENT_SECRET=your_reddit_client_secret_here
REDDIT_USERNAME=your_reddit_username_here

# ⏳ Add when ready:
REDDIT_PASSWORD=your_reddit_password_here

## 3. Run the Application (1 minute)

### Terminal 1 - Backend API
```bash
python run_api.py
```
API running at: http://localhost:8000

### Terminal 2 - Frontend Dashboard
```bash
cd frontend
npm run dev
```
Dashboard at: http://localhost:3000

### Terminal 3 - Test Data Collection
```bash
python run_collection.py once
```

## 4. Access the Dashboard

Open your browser: **http://localhost:3000**

You should see:
- ✅ **Dashboard**: Latest trends from all sources
- ✅ **History**: Historical trend data
- ✅ **Spikes**: Viral trends across platforms
- ✅ **Analytics**: Charts and insights

## What's Next?

### Enable S3 Storage (Optional)

1. Get AWS credentials from your manager
2. Update `.env`:
   ```env
   AWS_ACCESS_KEY_ID=your_key
   AWS_SECRET_ACCESS_KEY=your_secret
   USE_S3=true
   ```
3. Restart the API: `python run_api.py`

### Add Your Reddit Password

Update `.env`:
```env
REDDIT_PASSWORD=your_actual_password
```

### Setup Daily Automation

Instead of `python run_collection.py once`, run:
```bash
python run_collection.py
```

This will schedule daily collection at 3:00 AM (configurable in `.env`).

## Troubleshooting

### "Module not found" error
```bash
# Make sure you're in the virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r backend/requirements.txt
```

### API returns empty data
```bash
# Run collection first
python run_collection.py once
```

### Frontend can't connect to API
Check that the API is running on port 8000:
```bash
curl http://localhost:8000/health
```

## Common Commands

```bash
# Run collection once (testing)
python run_collection.py once

# Run scheduled collection (daily at 3 AM)
python run_collection.py

# Start API server
python run_api.py

# Start frontend dev server
cd frontend && npm run dev

# Build frontend for production
cd frontend && npm run build

# View API documentation
# Open: http://localhost:8000/docs
```

## Need Help?

- 📖 Full documentation: See `README.md`
- 🚀 Deployment guide: See `DEPLOYMENT.md`
- 🐛 Issues: Open a GitHub issue

---

**Enjoy tracking DACH trends! 🇩🇪🇦🇹🇨🇭**

