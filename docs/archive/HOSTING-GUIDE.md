# 🚀 Hosting & CI/CD Guide for Automated Video Generation

## ❌ GitHub Pages Won't Work
**GitHub Pages is for static websites only** - it can't run Python scripts or cron jobs.

You need a compute platform that supports:
- Python execution
- Cron jobs / scheduled tasks
- File storage
- API access (AWS Bedrock, Google AI)

---

## ✅ Best Hosting Options (Ranked)

### 1. **AWS EC2 + EventBridge (Recommended)**
**Cost**: $5-20/month | **Complexity**: Medium | **Reliability**: Excellent

**Why Best:**
- ✅ You already use AWS Bedrock (same account)
- ✅ Full control over environment
- ✅ EventBridge for reliable scheduling
- ✅ S3 for video storage
- ✅ Can scale easily

**Setup:**
```bash
# Launch EC2 instance (t2.micro = $8/month)
# Install dependencies
sudo apt update
sudo apt install python3-pip
pip3 install -r requirements.txt

# Set up AWS credentials (already configured)
# Clone your repo
git clone <your-repo>

# Create EventBridge rule (runs daily at 9 AM)
aws events put-rule --name daily-video-gen --schedule-expression "cron(0 9 * * ? *)"
aws events put-targets --rule daily-video-gen --targets "Id"="1","Arn"="<lambda-or-ec2>"
```

**Pros**: Most reliable, best AWS integration, full control
**Cons**: Slightly more expensive than alternatives

---

### 2. **GitHub Actions (Free Tier)**
**Cost**: FREE (2,000 minutes/month) | **Complexity**: Low | **Reliability**: Good

**Why Good:**
- ✅ Completely free for small projects
- ✅ Easy GitHub integration
- ✅ Built-in CI/CD
- ✅ Cron scheduling built-in

**Setup:**
Create `.github/workflows/daily-videos.yml`:

```yaml
name: Daily Video Generation

on:
  schedule:
    - cron: '0 9 * * *'  # 9 AM UTC daily
  workflow_dispatch:  # Manual trigger

jobs:
  generate-videos:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Set AWS credentials
      env:
        AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
        AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
        AWS_REGION: ${{ secrets.AWS_REGION }}
        GOOGLE_API_KEY: ${{ secrets.GOOGLE_API_KEY }}
      run: |
        echo "Credentials set"
    
    - name: Generate Math Videos
      run: python manim-generator/daily_math.py
    
    - name: Generate Physics Videos
      run: python manim-generator/daily_physics.py
    
    - name: Upload artifacts
      uses: actions/upload-artifact@v3
      with:
        name: video-scripts
        path: manim-generator/output/scripts/
```

**Pros**: Free, easy setup, no server management
**Cons**: 2,000 min/month limit (~66 min/day), public logs

---

### 3. **Heroku (with Scheduler Add-on)**
**Cost**: $7/month | **Complexity**: Low | **Reliability**: Good

**Why Good:**
- ✅ Very easy deployment
- ✅ Built-in scheduler
- ✅ Simple git-based deployment

**Setup:**
```bash
# Install Heroku CLI
heroku create manim-video-gen
heroku addons:create scheduler:standard  # $7/month

# Set environment variables
heroku config:set AWS_ACCESS_KEY_ID=your-key
heroku config:set AWS_SECRET_ACCESS_KEY=your-secret
heroku config:set GOOGLE_API_KEY=your-key

# Deploy
git push heroku main

# Configure scheduler (via Heroku dashboard)
# Command: python manim-generator/daily_all.py
# Frequency: Daily at 9:00 AM
```

**Pros**: Easiest deployment, auto-scaling, good reliability
**Cons**: More expensive than EC2 for compute time

---

### 4. **Google Cloud Functions + Cloud Scheduler**
**Cost**: ~$2-5/month | **Complexity**: Medium | **Reliability**: Excellent

**Why Good:**
- ✅ Pay only for execution time
- ✅ Integrated with Google AI (Gemini)
- ✅ Cloud Scheduler built-in
- ✅ Serverless (no server management)

**Setup:**
```bash
# Deploy function
gcloud functions deploy generate-videos \
  --runtime python311 \
  --trigger-http \
  --entry-point main \
  --set-env-vars GOOGLE_API_KEY=your-key

# Create scheduler
gcloud scheduler jobs create http daily-videos \
  --schedule="0 9 * * *" \
  --uri="https://REGION-PROJECT.cloudfunctions.net/generate-videos" \
  --http-method=POST
```

**Pros**: Pay-per-use, serverless, Google AI integration
**Cons**: Cold start latency, function timeout limits

---

### 5. **DigitalOcean Droplet**
**Cost**: $6/month | **Complexity**: Low | **Reliability**: Good

**Why Good:**
- ✅ Simple VPS
- ✅ Very affordable
- ✅ Easy cron setup

**Setup:**
```bash
# SSH into droplet
ssh root@your-droplet-ip

# Install dependencies
apt update && apt install python3 python3-pip git
pip3 install -r requirements.txt

# Set up cron
crontab -e

# Add line:
0 9 * * * cd /root/manim-shorts-generator && python3 manim-generator/daily_all.py >> /var/log/video-gen.log 2>&1
```

**Pros**: Simple, cheap, full control
**Cons**: Manual server management, no auto-scaling

---

## 📊 Comparison Table

| Platform | Cost/Month | Setup Time | Reliability | Best For |
|----------|------------|------------|-------------|----------|
| **AWS EC2** | $8-20 | 2 hours | ⭐⭐⭐⭐⭐ | Production, Scale |
| **GitHub Actions** | FREE | 30 min | ⭐⭐⭐⭐ | Testing, Small Projects |
| **Heroku** | $7 | 15 min | ⭐⭐⭐⭐ | Quick Deploy |
| **Google Cloud** | $2-5 | 1 hour | ⭐⭐⭐⭐⭐ | Serverless, Gemini Users |
| **DigitalOcean** | $6 | 1 hour | ⭐⭐⭐⭐ | Budget, Simple |

---

## 🎯 My Recommendation: Start with GitHub Actions, Scale to AWS EC2

### Phase 1: GitHub Actions (Month 1-2)
**Why**: Free, easy, test your workflow

```bash
# Setup steps:
1. Push code to GitHub (private repo)
2. Add secrets: AWS keys, Google API key
3. Create workflow file (see example above)
4. Test with manual trigger
5. Enable daily schedule
```

**Limitations**:
- 2,000 minutes/month = ~66 min/day
- If generation takes 5 min/video × 20 videos = 100 min/day ❌
- **Solution**: Generate scripts only (--no-render), render locally

### Phase 2: AWS EC2 (When scaling)
**Why**: Unlimited runtime, full control, AWS integration

```bash
# Migration steps:
1. Launch EC2 instance (t2.small = $17/month)
2. Install Python + dependencies
3. Clone GitHub repo
4. Set up cron or EventBridge
5. Store videos in S3
6. (Optional) Use Lambda for rendering
```

---

## 🔧 Recommended Workflow

### Development (Local):
```bash
python daily_all.py  # Test locally
```

### CI/CD (GitHub Actions - Free):
```yaml
# Generate scripts daily (fast, < 10 min)
- Daily script generation (math, physics, chemistry)
- Upload to S3 or commit to repo
- Notify on failure
```

### Production (AWS EC2):
```bash
# Full pipeline with rendering
- Generate scripts (10 min)
- Render with Manim (60-120 min)
- Upload to S3
- (Optional) Auto-upload to YouTube API
```

---

## 📁 File Structure for Deployment

```
manim-shorts-generator/
├── manim-generator/
│   ├── daily_all.py          # Master script (one command)
│   ├── daily_math.py          # Math automation
│   ├── daily_physics.py       # Physics automation
│   ├── requirements.txt       # Dependencies
│   ├── .env                   # API keys (DO NOT COMMIT)
│   └── output/
│       ├── scripts/           # Generated scripts
│       └── videos/            # Rendered videos
├── .github/
│   └── workflows/
│       └── daily-videos.yml   # GitHub Actions config
├── .gitignore                 # Ignore .env, videos
└── README.md
```

---

## 🔒 Security Best Practices

### 1. Environment Variables (Never commit API keys!)
```bash
# .env file (add to .gitignore)
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
AWS_REGION=us-east-1
GOOGLE_API_KEY=your-key
```

### 2. GitHub Secrets
```bash
# Add in repo: Settings > Secrets > Actions
AWS_ACCESS_KEY_ID
AWS_SECRET_ACCESS_KEY
GOOGLE_API_KEY
```

### 3. AWS IAM Roles (EC2)
Instead of access keys, use IAM roles for EC2 instances.

---

## 💰 Cost Breakdown (Monthly)

### Budget Option (~$0-6/month):
- GitHub Actions (Free tier): $0
- DigitalOcean Droplet: $6
- S3 Storage (10GB): $0.23
- **Total: $6.23/month**

### Recommended Option (~$15-20/month):
- AWS EC2 (t2.small): $17
- S3 Storage (50GB): $1.15
- AWS Bedrock API: ~$2-5 (pay per use)
- **Total: $20-25/month**

### Pro Option (~$30-50/month):
- AWS EC2 (t2.medium): $34
- S3 + CloudFront: $5
- AWS Bedrock: $5-10
- **Total: $44-49/month**
- **Capacity**: 100+ videos/day

---

## 🚀 Quick Start Commands

### Test Locally:
```bash
cd manim-generator
python daily_all.py
```

### Deploy to GitHub Actions:
```bash
git add .github/workflows/daily-videos.yml
git commit -m "Add daily automation"
git push
```

### Deploy to EC2:
```bash
# SSH into EC2
ssh -i your-key.pem ubuntu@your-ec2-ip

# Clone and setup
git clone <your-repo>
cd manim-shorts-generator/manim-generator
pip3 install -r requirements.txt

# Add to cron
crontab -e
# Add: 0 9 * * * cd /home/ubuntu/manim-shorts-generator/manim-generator && python3 daily_all.py
```

---

## 📊 My Final Recommendation

**For You Specifically:**

1. ✅ **Start with GitHub Actions** (Free, 1 month testing)
   - Generate scripts only (--no-render)
   - Test workflow reliability
   - Commit scripts to repo daily

2. ✅ **Scale to AWS EC2** (Month 2+, $20/month)
   - Full rendering pipeline
   - Unlimited runtime
   - S3 storage for videos
   - EventBridge for scheduling
   - IAM roles for security

3. ✅ **Add YouTube Upload** (Month 3+)
   - YouTube Data API
   - Auto-upload rendered videos
   - Schedule publishing
   - Full automation!

**This gives you the best balance of cost, reliability, and scalability!**
