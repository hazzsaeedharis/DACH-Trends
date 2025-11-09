# DACH Trends Dashboard 🚀

A full-stack web application that tracks and visualizes trending topics in the DACH region (Germany, Austria, Switzerland) from multiple sources including Google Trends, Twitter, Reddit, Instagram, TikTok, and Amazon Best Sellers.

![DACH Trends Dashboard](https://img.shields.io/badge/status-production-green)
![Python](https://img.shields.io/badge/python-3.9+-blue)
![React](https://img.shields.io/badge/react-18.2-blue)

## 🌟 Features

- **Multi-Source Collection**: Aggregates trends from 6+ data sources
- **AI-Powered Categorization**: Uses Groq AI to categorize trends by industry
- **Spike Detection**: Identifies viral trends appearing across multiple platforms
- **Real-Time Dashboard**: Modern React UI with live updates
- **Historical Analysis**: Track trends over time with interactive charts
- **AWS S3 Integration**: Automatic backup to cloud storage
- **Modular Architecture**: Easy to add/remove data sources
- **Daily Automation**: Scheduled collection with APScheduler

## 📋 Table of Contents

- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Deployment](#deployment)
- [Contributing](#contributing)

## 🏗️ Architecture

```
DACH-Trends/
├── backend/
│   ├── collectors/      # Modular data collectors
│   ├── storage/         # Database, S3, local storage
│   ├── analyzer/        # AI-powered trend analysis
│   ├── api/             # FastAPI REST endpoints
│   └── scheduler/       # Daily automation
├── frontend/
│   ├── src/
│   │   ├── components/  # Reusable UI components
│   │   ├── pages/       # Dashboard, History, Spikes, Analytics
│   │   └── services/    # API client
└── data/                # Local trend storage
```

**Tech Stack:**
- **Backend**: Python, FastAPI, SQLite, Groq AI
- **Frontend**: React, Vite, TailwindCSS, Recharts
- **Storage**: SQLite + AWS S3 (optional)
- **Scheduling**: APScheduler

## 📦 Prerequisites

### Required

- **Python 3.9+**
- **Node.js 18+** and npm
- **Git**

### API Keys (Required)

You need API keys from the following services:

1. **Groq API** (Free) - AI categorization
   - Sign up at: https://console.groq.com
   
2. **Twitter API** (Free tier available)
   - Apply at: https://developer.twitter.com/en/portal/dashboard

3. **Reddit API** (Free)
   - Create app at: https://www.reddit.com/prefs/apps

### Optional

- **AWS Account** - For S3 storage (optional but recommended)
- Instagram & TikTok use web scraping (no API keys needed)

## 🚀 Installation

### 1. Clone the Repository

\`\`\`bash
git clone https://github.com/yourusername/DACH-Trends.git
cd DACH-Trends
\`\`\`

### 2. Backend Setup

\`\`\`bash
# Create Python virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\\Scripts\\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt
\`\`\`

### 3. Frontend Setup

\`\`\`bash
cd frontend
npm install
cd ..
\`\`\`

### 4. Configuration

Copy the example environment file and add your API keys:

\`\`\`bash
cp .env.example .env
\`\`\`

Edit `.env` and fill in your credentials:

\`\`\`env
# Groq API (AI for trend categorization)
GROQ_API_KEY=your_groq_api_key_here

# Twitter API v2
TWITTER_API_KEY=your_api_key
TWITTER_API_SECRET=your_api_secret
TWITTER_BEARER_TOKEN=your_bearer_token
TWITTER_ACCESS_TOKEN=your_access_token
TWITTER_ACCESS_TOKEN_SECRET=your_access_token_secret

# Reddit API
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_USERNAME=your_reddit_username
REDDIT_PASSWORD=your_reddit_password

# AWS (Optional - for S3 storage)
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
S3_BUCKET_NAME=your-bucket-name
USE_S3=false  # Set to true when AWS is configured
\`\`\`

## 🔑 Getting API Keys

### Groq API (Required)

1. Visit https://console.groq.com
2. Sign up for a free account
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key to your `.env` file

### Twitter API (Required)

1. Go to https://developer.twitter.com/en/portal/dashboard
2. Create a new app (Free tier available)
3. Navigate to "Keys and tokens"
4. Generate all required tokens:
   - API Key & Secret
   - Bearer Token
   - Access Token & Secret
5. Copy all tokens to your `.env` file

### Reddit API (Required)

1. Visit https://www.reddit.com/prefs/apps
2. Scroll down and click "Create App" or "Create Another App"
3. Fill in the form:
   - **Name**: DACH Trends Tracker
   - **App type**: Select "script"
   - **Redirect URI**: http://localhost:8080
4. Click "Create app"
5. Copy the Client ID (under app name) and Client Secret to `.env`

### AWS S3 (Optional)

1. Log into AWS Console
2. **Create S3 Bucket**:
   - Go to S3 service
   - Click "Create bucket"
   - Name: `cosmos-internal-data-lake` (or your choice)
   - Region: `eu-central-1` (Frankfurt - closest to DACH)
   - Keep default settings
   - Click "Create bucket"

3. **Create IAM User**:
   - Go to IAM service
   - Click "Users" → "Create user"
   - Username: `dach-trends-bot`
   - Attach policy: `AmazonS3FullAccess`
   - Click "Create user"

4. **Create Access Keys**:
   - Click on the new user
   - Go to "Security credentials" tab
   - Click "Create access key"
   - Select "Application running outside AWS"
   - Download the credentials
   - Add to `.env` file

## 🎯 Usage

### Running Locally

#### Option 1: Run Everything (Recommended for Testing)

\`\`\`bash
# Terminal 1 - Start Backend API
python run_api.py

# Terminal 2 - Start Frontend
cd frontend
npm run dev

# Terminal 3 - Run Collection Once (for testing)
python run_collection.py once
\`\`\`

- **Dashboard**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs

#### Option 2: Production Mode

\`\`\`bash
# Start the scheduler (runs daily at 3 AM)
python run_collection.py

# In another terminal, start the API
python run_api.py

# In another terminal, build and serve frontend
cd frontend
npm run build
npm run preview
\`\`\`

### Testing Data Collection

Run a single collection manually:

\`\`\`bash
python run_collection.py once
\`\`\`

This will:
- Collect trends from all configured sources
- Analyze and categorize them using AI
- Detect spike events
- Store in database and local files
- Upload to S3 (if configured)

## 📊 API Documentation

### Endpoints

#### GET `/api/trends/latest`
Get the most recent trends

**Query Parameters:**
- `limit` (int): Number of trends to return (1-200)
- `source` (string): Filter by source (google_trends, twitter, etc.)
- `industry` (string): Filter by industry

**Example:**
\`\`\`bash
curl http://localhost:8000/api/trends/latest?limit=20&source=twitter
\`\`\`

#### GET `/api/trends/history`
Get historical trends

**Query Parameters:**
- `days` (int): Number of days to retrieve (1-30)
- `source` (string): Optional filter by source

**Example:**
\`\`\`bash
curl http://localhost:8000/api/trends/history?days=7
\`\`\`

#### GET `/api/spikes`
Get spike events (viral trends)

**Query Parameters:**
- `days` (int): Number of days to retrieve (1-30)

#### GET `/api/analytics`
Get aggregated analytics and insights

**Query Parameters:**
- `days` (int): Analysis period (1-30)

### Full API Documentation

Visit http://localhost:8000/docs for interactive Swagger documentation.

## 🚢 Deployment

### AWS EC2 Deployment

1. **Launch EC2 Instance**:
   - AMI: Ubuntu 22.04
   - Instance Type: t3.medium (recommended)
   - Security Group: Allow ports 22, 80, 443, 8000

2. **Install Dependencies**:

\`\`\`bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.9+
sudo apt install python3 python3-pip python3-venv -y

# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Clone repository
git clone https://github.com/yourusername/DACH-Trends.git
cd DACH-Trends

# Setup backend
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt

# Setup frontend
cd frontend
npm install
npm run build
cd ..
\`\`\`

3. **Configure systemd Services**:

Create `/etc/systemd/system/dach-api.service`:

\`\`\`ini
[Unit]
Description=DACH Trends API
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/DACH-Trends
Environment="PATH=/home/ubuntu/DACH-Trends/venv/bin"
ExecStart=/home/ubuntu/DACH-Trends/venv/bin/python run_api.py
Restart=always

[Install]
WantedBy=multi-user.target
\`\`\`

Create `/etc/systemd/system/dach-scheduler.service`:

\`\`\`ini
[Unit]
Description=DACH Trends Scheduler
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/DACH-Trends
Environment="PATH=/home/ubuntu/DACH-Trends/venv/bin"
ExecStart=/home/ubuntu/DACH-Trends/venv/bin/python run_collection.py
Restart=always

[Install]
WantedBy=multi-user.target
\`\`\`

4. **Start Services**:

\`\`\`bash
sudo systemctl daemon-reload
sudo systemctl enable dach-api dach-scheduler
sudo systemctl start dach-api dach-scheduler
\`\`\`

5. **Setup Nginx** (Optional - for production):

\`\`\`bash
sudo apt install nginx -y
\`\`\`

Configure Nginx to proxy requests to the API and serve the frontend.

### Docker Deployment (Alternative)

\`\`\`bash
# Coming soon
docker-compose up -d
\`\`\`

## 🔧 Troubleshooting

### Common Issues

**1. API Collection Fails**

Check that all API keys are correctly configured:
\`\`\`bash
python -c "from backend.config import settings; print('Groq:', settings.GROQ_API_KEY[:10]); print('Twitter:', settings.TWITTER_BEARER_TOKEN[:10])"
\`\`\`

**2. Database Errors**

Reset the database:
\`\`\`bash
rm data/cosmos.db
python run_collection.py once
\`\`\`

**3. S3 Upload Fails**

Verify AWS credentials and bucket permissions:
\`\`\`bash
aws s3 ls s3://cosmos-internal-data-lake/
\`\`\`

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Adding a New Data Source

1. Create a new collector in `backend/collectors/your_source.py`
2. Inherit from `BaseCollector`
3. Implement `collect()` and `is_configured()` methods
4. Add to `COLLECTORS` list in `backend/scheduler/daily_job.py`

Example:

\`\`\`python
from backend.collectors.base_collector import BaseCollector

class YourCollector(BaseCollector):
    def __init__(self):
        super().__init__("your_source")
    
    def is_configured(self) -> bool:
        return True  # Check if API keys are set
    
    def collect(self):
        # Your collection logic
        trends = []
        # ... fetch data ...
        for item in data:
            trend = self.format_trend(
                keyword=item['keyword'],
                country='DE',
                volume=item['volume']
            )
            trends.append(trend)
        return trends
\`\`\`

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Groq](https://groq.com/) for fast AI inference
- [pytrends](https://github.com/GeneralMills/pytrends) for Google Trends access
- [FastAPI](https://fastapi.tiangolo.com/) for the excellent web framework
- [React](https://react.dev/) and [TailwindCSS](https://tailwindcss.com/) for the UI

## 📧 Support

For issues, questions, or contributions, please:
- Open an issue on GitHub
- Contact the maintainers

---

**Built with ❤️ for tracking trends in the DACH region**

