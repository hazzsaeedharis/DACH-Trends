# Deployment Guide for DACH Trends Dashboard

This guide covers different deployment scenarios for the DACH Trends Dashboard.

## Table of Contents

- [Local Development](#local-development)
- [AWS Deployment](#aws-deployment)
- [Docker Deployment](#docker-deployment)
- [Production Checklist](#production-checklist)

## Local Development

### Quick Start

1. **Install Dependencies**:

\`\`\`bash
# Backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
pip install -r backend/requirements.txt

# Frontend
cd frontend
npm install
cd ..
\`\`\`

2. **Configure Environment**:

Edit `.env` with your API keys (see README.md for how to get keys)

3. **Run Services**:

\`\`\`bash
# Terminal 1: Backend API
python run_api.py

# Terminal 2: Frontend Dev Server
cd frontend && npm run dev

# Terminal 3: Test Collection
python run_collection.py once
\`\`\`

4. **Access Dashboard**:
   - Frontend: http://localhost:3000
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## AWS Deployment

### Prerequisites

- AWS Account
- Domain name (optional but recommended)
- Basic knowledge of AWS services

### Architecture

```
┌─────────────┐
│   Route 53  │ (Optional - DNS)
└──────┬──────┘
       │
┌──────▼──────┐
│     ALB     │ (Optional - Load Balancer)
└──────┬──────┘
       │
┌──────▼──────┐       ┌─────────────┐
│  EC2 Instance│◄──────┤  S3 Bucket  │
│   (Ubuntu)   │       │ (cosmos...)  │
└──────┬──────┘       └─────────────┘
       │
┌──────▼──────┐
│   RDS/SQLite│ (Database)
└─────────────┘
```

### Step-by-Step Deployment

#### 1. Create S3 Bucket

\`\`\`bash
aws s3 mb s3://cosmos-internal-data-lake --region eu-central-1
\`\`\`

Or via AWS Console:
1. Go to S3 service
2. Click "Create bucket"
3. Name: `cosmos-internal-data-lake`
4. Region: `eu-central-1` (Frankfurt)
5. Keep default settings
6. Click "Create"

#### 2. Create IAM User for S3 Access

\`\`\`bash
# Create IAM user
aws iam create-user --user-name dach-trends-bot

# Attach S3 policy
aws iam attach-user-policy \\
  --user-name dach-trends-bot \\
  --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess

# Create access keys
aws iam create-access-key --user-name dach-trends-bot
\`\`\`

Save the Access Key ID and Secret Access Key!

#### 3. Launch EC2 Instance

**Recommended Specs:**
- **Instance Type**: t3.medium (2 vCPU, 4GB RAM)
- **AMI**: Ubuntu 22.04 LTS
- **Storage**: 30GB gp3
- **Security Group**: 
  - SSH (22) from your IP
  - HTTP (80) from anywhere
  - HTTPS (443) from anywhere
  - Custom TCP (8000) from anywhere (for API)

Launch via console or CLI:

\`\`\`bash
aws ec2 run-instances \\
  --image-id ami-0e872aee57663ae2d \\  # Ubuntu 22.04 eu-central-1
  --instance-type t3.medium \\
  --key-name your-key-pair \\
  --security-group-ids sg-xxxxx \\
  --subnet-id subnet-xxxxx
\`\`\`

#### 4. Configure EC2 Instance

SSH into your instance:

\`\`\`bash
ssh -i your-key.pem ubuntu@your-ec2-ip
\`\`\`

Install dependencies:

\`\`\`bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install python3 python3-pip python3-venv -y

# Install Node.js 18
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Install Git
sudo apt install git -y

# Install Nginx (for reverse proxy)
sudo apt install nginx -y
\`\`\`

#### 5. Clone and Setup Application

\`\`\`bash
# Clone repository
cd /home/ubuntu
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

# Create .env file
cp .env.example .env
nano .env  # Edit with your API keys and AWS credentials
\`\`\`

#### 6. Create Systemd Services

**API Service** - Create `/etc/systemd/system/dach-api.service`:

\`\`\`ini
[Unit]
Description=DACH Trends API Service
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/DACH-Trends
Environment="PATH=/home/ubuntu/DACH-Trends/venv/bin"
Environment="PYTHONPATH=/home/ubuntu/DACH-Trends"
ExecStart=/home/ubuntu/DACH-Trends/venv/bin/python run_api.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
\`\`\`

**Scheduler Service** - Create `/etc/systemd/system/dach-scheduler.service`:

\`\`\`ini
[Unit]
Description=DACH Trends Collection Scheduler
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/DACH-Trends
Environment="PATH=/home/ubuntu/DACH-Trends/venv/bin"
Environment="PYTHONPATH=/home/ubuntu/DACH-Trends"
ExecStart=/home/ubuntu/DACH-Trends/venv/bin/python run_collection.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
\`\`\`

Enable and start services:

\`\`\`bash
sudo systemctl daemon-reload
sudo systemctl enable dach-api dach-scheduler
sudo systemctl start dach-api dach-scheduler

# Check status
sudo systemctl status dach-api
sudo systemctl status dach-scheduler

# View logs
sudo journalctl -u dach-api -f
sudo journalctl -u dach-scheduler -f
\`\`\`

#### 7. Configure Nginx

Create `/etc/nginx/sites-available/dach-trends`:

\`\`\`nginx
server {
    listen 80;
    server_name your-domain.com;  # Replace with your domain or IP

    # Serve frontend
    location / {
        root /home/ubuntu/DACH-Trends/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # Proxy API requests
    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    # API docs
    location /docs {
        proxy_pass http://localhost:8000/docs;
        proxy_set_header Host $host;
    }
}
\`\`\`

Enable site:

\`\`\`bash
sudo ln -s /etc/nginx/sites-available/dach-trends /etc/nginx/sites-enabled/
sudo nginx -t  # Test configuration
sudo systemctl restart nginx
\`\`\`

#### 8. Setup SSL (Optional but Recommended)

\`\`\`bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
\`\`\`

### AWS NAT Gateway for Anonymous IP (Optional)

If you need to route traffic through a static IP:

1. **Create NAT Gateway**:
   - Go to VPC service → NAT Gateways
   - Click "Create NAT gateway"
   - Select public subnet
   - Allocate Elastic IP
   - Create

2. **Update Route Table**:
   - Edit route table for private subnet
   - Add route: 0.0.0.0/0 → NAT Gateway

3. **Move EC2 to Private Subnet**:
   - Update instance networking
   - Use bastion host or Session Manager for access

## Docker Deployment

### Build and Run

\`\`\`bash
# Build images
docker-compose build

# Run services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
\`\`\`

### docker-compose.yml

\`\`\`yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - GROQ_API_KEY=${GROQ_API_KEY}
      - TWITTER_BEARER_TOKEN=${TWITTER_BEARER_TOKEN}
      # ... other env vars
    volumes:
      - ./data:/app/data
    restart: unless-stopped

  scheduler:
    build: .
    command: python run_collection.py
    environment:
      - GROQ_API_KEY=${GROQ_API_KEY}
      # ... other env vars
    volumes:
      - ./data:/app/data
    restart: unless-stopped

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - api
    restart: unless-stopped
\`\`\`

## Production Checklist

### Security

- [ ] Change default passwords
- [ ] Use environment variables for secrets
- [ ] Enable SSL/TLS
- [ ] Configure firewall rules
- [ ] Use IAM roles (for EC2) instead of access keys
- [ ] Enable AWS CloudWatch for monitoring
- [ ] Setup log rotation

### Performance

- [ ] Enable Nginx gzip compression
- [ ] Configure caching headers
- [ ] Use CDN for frontend assets (CloudFront)
- [ ] Monitor API response times
- [ ] Set up database indexes

### Monitoring

- [ ] Setup CloudWatch alarms
- [ ] Configure error tracking (Sentry)
- [ ] Monitor disk space
- [ ] Track API rate limits
- [ ] Setup uptime monitoring

### Backup

- [ ] S3 versioning enabled
- [ ] Regular database backups
- [ ] Backup configuration files
- [ ] Document recovery procedures

### Maintenance

- [ ] Setup automated updates
- [ ] Schedule regular health checks
- [ ] Plan for zero-downtime deployments
- [ ] Document runbook procedures

## Troubleshooting

### Services Won't Start

\`\`\`bash
# Check service status
sudo systemctl status dach-api
sudo systemctl status dach-scheduler

# View detailed logs
sudo journalctl -u dach-api -n 100 --no-pager
sudo journalctl -u dach-scheduler -n 100 --no-pager

# Test manually
cd /home/ubuntu/DACH-Trends
source venv/bin/activate
python run_api.py  # Should show startup messages
\`\`\`

### Database Issues

\`\`\`bash
# Check database file
ls -lh data/cosmos.db

# Reset database
rm data/cosmos.db
python run_collection.py once
\`\`\`

### S3 Upload Fails

\`\`\`bash
# Test AWS credentials
aws s3 ls s3://cosmos-internal-data-lake/

# Check IAM permissions
aws iam list-attached-user-policies --user-name dach-trends-bot
\`\`\`

### High Memory Usage

\`\`\`bash
# Check memory
free -h

# Restart services
sudo systemctl restart dach-api dach-scheduler
\`\`\`

## Scaling

For high-traffic scenarios:

1. **Horizontal Scaling**:
   - Use Auto Scaling Groups
   - Add Application Load Balancer
   - Separate database to RDS

2. **Caching**:
   - Add Redis for API caching
   - Use CloudFront CDN

3. **Database**:
   - Migrate to PostgreSQL/RDS
   - Enable read replicas

---

**Questions?** Open an issue on GitHub or consult the main README.

