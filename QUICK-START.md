# Quick Start Guide

Get your first video in 5 minutes! ⚡

---

## ✅ Prerequisites

```bash
# Check you have:
python --version  # Python 3.10+
pip --version     # pip package manager
```

---

## 🚀 Installation

### 1. Clone & Install
```bash
cd manim-generator
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
# Copy example environment file
copy .env.example .env

# Edit .env and add your keys:
# - AWS_ACCESS_KEY_ID
# - AWS_SECRET_ACCESS_KEY
```

### 3. Test Installation
```bash
python src/youtube_metadata_generator.py
# Should generate test_metadata.json
```

---

## 🎬 Generate Your First Video

### Option 1: Single Video (Quickest)
```bash
python generate_supervised.py
```

**What happens:**
1. Picks a random problem
2. Generates script with Claude AI
3. Creates Manim animation
4. Generates voice narration
5. Composes final video

**Output:** `output/videos/[problem_id]/[problem_id].mp4`

### Option 2: Daily Batch (5 Videos)
```bash
python daily_batch_all_categories.py
```

**What happens:**
1. Shows today's selection (3 rotating + 2 DSA)
2. Generates 5 videos in parallel
3. Retries failures automatically
4. Guarantees 5 videos output

**Time:** ~15-20 minutes for 5 videos

---

## 📤 Upload to YouTube

### First Time Setup
```bash
# 1. Get YouTube API credentials from Google Cloud Console
# 2. Save as client_secrets.json in project root
# 3. Run uploader (opens browser for authentication)
python upload_all_videos.py --dry-run
```

### Upload Videos
```bash
# With AI-generated titles (recommended)
python upload_all_videos.py --privacy public

# Without AI (basic titles)
python upload_all_videos.py --privacy public --no-ai
```

---

## 🎯 Daily Workflow

### Morning (10 minutes)
```bash
# Generate 5 videos
python daily_batch_all_categories.py
```

### Review (5 minutes)
- Check `output/videos/` folder
- Preview videos
- Verify quality

### Upload (5 minutes)
```bash
# Upload with AI metadata
python upload_all_videos.py --privacy public
```

**Total time:** ~20 minutes for 5 professional videos! 🚀

---

## 📊 Generate More Problems

Your database currently has **173/900 problems**.

### Generate Urgent Categories
```bash
python scripts/bulk_problem_generator.py
# Choose option 2 (Algebra + Physics)
```

### Generate All to 100
```bash
python scripts/bulk_problem_generator.py
# Choose option 4 (All categories to 100)
```

---

## 🔍 Common Commands

```bash
# Check problem database
python -c "import json; data=json.load(open('data/problems.json')); print(f'Total: {len(data)} problems')"

# Test AI metadata
python src/youtube_metadata_generator.py

# Generate specific category
python generate_by_category.py geometry 5

# Parallel generation
python generate_supervised_parallel.py --count 10 --workers 4
```

---

## 📚 Next Steps

1. **Read Full Documentation**: [docs/README.md](docs/README.md)
2. **Daily Workflow Guide**: [docs/guides/daily-workflow.md](docs/guides/daily-workflow.md)
3. **All Commands**: [docs/reference/commands.md](docs/reference/commands.md)
4. **Feature Docs**: [docs/features/](docs/features/)

---

## 🆘 Troubleshooting

### Video Generation Fails
```bash
# Check logs
type logs\manim_shorts.log

# Test with single video
python generate_supervised.py
```

### Upload Fails
```bash
# Verify credentials
dir client_secrets.json

# Check token
dir token.pickle

# Re-authenticate
del token.pickle
python upload_all_videos.py
```

### AI Errors
- Check `.env` has valid AWS credentials
- Verify AWS Bedrock access in us-east-1
- Test with: `python src/ai_agents.py`

---

## ✅ You're Ready!

**Congratulations!** You can now:
- ✅ Generate 5 videos daily
- ✅ Upload with AI-optimized metadata
- ✅ Build your problem database
- ✅ Scale to 100+ problems per category

**Start producing:** `python daily_batch_all_categories.py`

---

**Questions?** Check [docs/README.md](docs/README.md) or open an issue!
