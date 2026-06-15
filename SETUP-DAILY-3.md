# Setup: Daily 3-Video Automation
**Quick setup guide for full AI pipeline**

---

## ✅ Prerequisites Check

### 1. Python Environment
```bash
# Check Python installed
python --version  # Should be 3.11+

# Check venv exists
cd manim-generator
dir venv  # Should exist with Scripts/ folder
```

### 2. API Keys in `.env`
```bash
# Required for full pipeline
AWS_ACCESS_KEY_ID=***           # Claude (script generation)
AWS_SECRET_ACCESS_KEY=***
AWS_DEFAULT_REGION=us-east-1
GOOGLE_API_KEY=***              # Gemini (problem generation + validation)

# Optional for YouTube upload
YOUTUBE_CLIENT_SECRETS=client_secrets.json
```

### 3. Dependencies Installed
```bash
# Activate venv
venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

---

## 🚀 First Run (Test)

### Step 1: Test Problem Generation

```bash
# Generate 3 problems without videos
python problem_curator.py --generate 3

# Should output:
# ✓ Generated 3 problems
# ✓ Saved to data/generated_problems.json
```

**If fails:** Check `GOOGLE_API_KEY` in `.env`

### Step 2: Test Video Generation (No Upload)

```bash
# Full pipeline without upload
python daily_3_auto.py --no-upload

# Expected: ~12-15 minutes
# Output: 3 videos in output/videos/
```

**If fails:** 
- Check AWS keys in `.env`
- Check logs: `type logs\manim_shorts.log`

### Step 3: Test Upload (Dry Run)

```bash
# Preview upload (no actual upload)
python daily_3_auto.py --dry-run

# Should show what would be uploaded
```

**If fails:** Run OAuth setup:
```bash
python upload_all_videos.py
# Browser opens → Login → Grant permission
```

### Step 4: Full Pipeline

```bash
# Complete automation
python daily_3_auto.py

# Or use batch file
daily_3_auto.bat
```

---

## ⏰ Setup Windows Task Scheduler

### Quick Setup

**1. Run as Admin:**
```bash
# Open Command Prompt as Administrator
cd C:\Users\nagan\OneDrive\Desktop\projects\manim-generator
```

**2. Create scheduled task (manual):**
- Open Task Scheduler (`Win + R` → `taskschd.msc`)
- Action → Create Task
- Name: `Daily 3 Math Shorts`
- Triggers tab → New:
  - Daily, 2:00 AM
  - Recur every 1 day
- Actions tab → New:
  - Program: `C:\Windows\System32\cmd.exe`
  - Arguments:
    ```
    /c "cd /d C:\Users\nagan\OneDrive\Desktop\projects\manim-generator && daily_3_auto.bat > logs\daily_output.log 2>&1"
    ```
- Conditions tab:
  - ✓ Wake computer to run task
  - ✗ Start only if on AC power (uncheck)
- Settings tab:
  - ✓ Run task as soon as possible if missed

**3. Test task:**
- Right-click task → Run
- Check `logs\daily_output.log`

---

## 🔧 Customize Categories

### Edit Batch File

Open `daily_3_auto.bat` and change line:

```batch
REM Default: geometry, algebra, probability
python daily_3_auto.py --categories geometry algebra probability

REM Physics focus:
python daily_3_auto.py --categories physics chemistry number_theory

REM Mixed:
python daily_3_auto.py --categories geometry physics combinatorics
```

### Weekly Rotation (Advanced)

Create multiple batch files:

**`daily_3_auto_math.bat`** (Mon/Wed/Fri)
```batch
python daily_3_auto.py --categories geometry algebra number_theory
```

**`daily_3_auto_science.bat`** (Tue/Thu/Sat)
```batch
python daily_3_auto.py --categories physics chemistry probability
```

**`daily_3_auto_puzzles.bat`** (Sunday)
```batch
python daily_3_auto.py --categories logic_puzzles combinatorics geometry
```

Then create 3 separate scheduled tasks pointing to each batch file.

---

## 📊 Monitor Automation

### Check Last Run

```bash
# View logs
type logs\manim_shorts.log

# Check generated videos
dir output\videos

# Check daily problems archive
dir data\daily_problems_*.json
```

### View Automation Summary

```bash
# Check last run JSON report
type logs\daily_automation_*.json

# Example output:
{
  "success": true,
  "problems_generated": 3,
  "videos_generated": 3,
  "videos_uploaded": 3,
  "duration_minutes": 13.2,
  "video_ids": ["geometry_auto_001", "algebra_auto_002", "probability_auto_003"]
}
```

### Telegram Notifications (Optional)

If using OpenClaw cron, you'll get notifications:

```
✅ Daily 3 Math Shorts Complete
   Problems: 3/3
   Videos: 3/3
   Uploaded: 3/3
   Duration: 12.4 min
```

---

## 🐛 Common Issues

### Issue: "No module named 'problem_curator'"

**Fix:**
```bash
# Make sure src/ folder exists
dir src

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "AI generation not available"

**Fix:**
```bash
# Check .env file exists
type .env

# Verify GOOGLE_API_KEY is set
echo %GOOGLE_API_KEY%

# If missing, create .env:
notepad .env
# Add: GOOGLE_API_KEY=your_key_here
```

### Issue: "Preview render failed"

**Not a problem!** System falls back to code-based validation. Videos still generate.

### Issue: High failure rate (all 3 videos fail)

**Fix:**
1. Check problem quality:
```bash
python problem_curator.py --generate 3
# Look for scores 70+
```

2. Lower validation threshold (temporary):
Edit `src/supervisor_agent.py`:
```python
MIN_CODE_SCORE = 65  # Was 70
```

### Issue: YouTube quota exceeded

**Symptoms:** Upload fails with "quota exceeded"

**Fix:**
- YouTube free tier: 10,000 units/day
- Each upload: ~1,600 units
- Max uploads: ~6/day
- **Solution:** Reduce to 2-3 videos/day or get verified account

---

## ✅ Setup Checklist

- [ ] Python 3.11+ installed
- [ ] Virtual environment created (`venv/`)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created with all API keys
- [ ] YouTube OAuth setup (run `upload_all_videos.py` once)
- [ ] Test run successful (`python daily_3_auto.py --no-upload`)
- [ ] Task Scheduler configured (2:00 AM daily)
- [ ] Telegram/notification setup (optional)

---

## 🎯 Next Steps After Setup

### Day 1-3: Monitor
- Check automation runs successfully
- Review video quality
- Verify uploads to YouTube
- Monitor API costs

### Week 1: Optimize
- Analyze which categories perform best
- Adjust problem generation prompts if needed
- Fine-tune upload times (2 AM vs other times)

### Week 2-4: Scale Decision
- If all 3 videos consistently approved: consider 5/day
- If <50% approval: improve problem quality
- If upload quota hit: reduce to 2/day or get verified

---

## 📞 Support Commands

```bash
# Test problem generation only
python problem_curator.py --generate 1 --category geometry

# Test video generation only (no upload)
python generate_supervised_parallel.py --count 1 --workers 1

# Test upload only
python upload_all_videos.py --dry-run

# Full pipeline test (no upload)
python daily_3_auto.py --no-upload

# Check logs
tail -f logs/manim_shorts.log  # Linux/WSL
type logs\manim_shorts.log     # Windows
```

---

**Setup Complete! 🎉**

Run your first automation:
```bash
daily_3_auto.bat
```

Expected: 3 videos in ~12-15 minutes, uploaded to YouTube automatically.

*Last Updated: May 29, 2026*
