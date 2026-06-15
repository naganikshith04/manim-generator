# Daily 3-Video Automation
**Full AI Pipeline: Generate Problems → Videos → Upload**

Generate 3 fresh videos daily with AI-generated problems. No database needed!

---

## 🚀 Quick Start

### Manual Run

**Windows:**
```bash
daily_3_auto.bat
```

**Or directly:**
```bash
python daily_3_auto.py
```

**Expected output:**
```
🎲 Generating 3 new problems...
   Categories: geometry, algebra, probability

📝 Category: geometry
   ✓ Best candidate: Circle Packing Puzzle
   ✓ Score: 87/100 (Grade B)
   ✅ APPROVED for video generation

📝 Category: algebra
   ✓ Best candidate: Surprising Polynomial Identity
   ✓ Score: 82/100 (Grade B)
   ✅ APPROVED for video generation

📝 Category: probability
   ✓ Best candidate: Birthday Paradox Twist
   ✓ Score: 91/100 (Grade A)
   ✅ APPROVED for video generation

💾 Saved 3 problems to: data/daily_problems_20260529.json

🎬 Generating 3 videos in parallel...
   Worker-1: geometry_auto_001 → APPROVED ✓
   Worker-2: algebra_auto_002 → APPROVED ✓
   Worker-3: probability_auto_003 → APPROVED ✓

✅ Generated 3/3 videos successfully

📤 Uploading 3 videos to YouTube...
   ✅ Uploaded: Circle Packing Puzzle
   ✅ Uploaded: Surprising Polynomial Identity
   ✅ Uploaded: Birthday Paradox Twist

✅ DAILY PIPELINE COMPLETE
   Problems generated: 3
   Videos generated: 3
   Videos uploaded: 3
   Duration: 12.4 minutes
```

---

## 📋 What It Does

### Complete Pipeline

```
Step 1: AI Problem Generation (2-3 min)
├─ Generate 3 candidate problems per category (Gemini AI)
├─ Score each on visual potential, wow factor, accessibility
├─ Pick best problem from each category
└─ Save approved problems to data/daily_problems_YYYYMMDD.json

Step 2: Video Generation (8-10 min, parallel)
├─ Worker 1: Geometry problem → script → render → video
├─ Worker 2: Algebra problem → script → render → video
└─ Worker 3: Probability problem → script → render → video

Step 3: YouTube Upload (1-2 min)
├─ Upload all 3 videos
├─ Add metadata, tags, descriptions
└─ Publish as public
```

**Total time:** 12-15 minutes for 3 complete videos

---

## ⚙️ Configuration

### Change Categories

**Default:** geometry, algebra, probability

**Customize:**
```bash
# Physics + Chemistry + Combinatorics
python daily_3_auto.py --categories physics chemistry combinatorics

# Math-only rotation
python daily_3_auto.py --categories geometry algebra number_theory
```

**Available categories:**
- geometry
- algebra
- probability
- physics
- chemistry
- number_theory
- combinatorics
- logic_puzzles

### Skip Upload (for testing)

```bash
# Generate only, no upload
python daily_3_auto.py --no-upload

# Dry run (preview what would upload)
python daily_3_auto.py --dry-run
```

---

## ⏰ Schedule Daily Automation

### Windows Task Scheduler

**1. Create Task:**
- Open Task Scheduler (`Win + R` → `taskschd.msc`)
- Create Task (not Basic Task)
- Name: "Daily 3 Math Shorts"

**2. Trigger:**
- Daily at 2:00 AM
- Recur every 1 day
- ✓ Enabled

**3. Action:**
- Program: `C:\Windows\System32\cmd.exe`
- Arguments: 
  ```
  /c "cd /d C:\Users\nagan\OneDrive\Desktop\projects\manim-generator && daily_3_auto.bat"
  ```

**4. Settings:**
- ✓ Allow task to run on demand
- ✓ Wake computer to run task
- ✓ Run task as soon as possible if missed

### OpenClaw Cron (Alternative)

```python
# From OpenClaw session
from cron import cron

cron(
    action='add',
    job={
        'name': 'Daily 3 math shorts',
        'schedule': {
            'kind': 'cron',
            'expr': '0 2 * * *',  # 2 AM daily
            'tz': 'Asia/Singapore'
        },
        'payload': {
            'kind': 'agentTurn',
            'message': 'Run daily 3-video automation for manim-generator',
            'timeoutSeconds': 1800  # 30 min timeout
        },
        'sessionTarget': 'isolated',
        'delivery': {
            'mode': 'announce',
            'to': 'your_telegram_username'
        }
    }
)
```

---

## 📊 Daily Output

### Files Created

**Problems:**
```
data/daily_problems_20260529.json   # 3 AI-generated problems
```

**Videos:**
```
output/videos/geometry_auto_001/geometry_auto_001_final.mp4
output/videos/algebra_auto_002/algebra_auto_002_final.mp4
output/videos/probability_auto_003/probability_auto_003_final.mp4
```

**Scripts:**
```
output/scripts/geometry_auto_001.py
output/scripts/algebra_auto_002.py
output/scripts/probability_auto_003.py
```

**Logs:**
```
logs/manim_shorts.log
logs/daily_automation_20260529.json
```

---

## 📈 Scaling Strategy

### Week 1: Test (3/day)
```
Mon-Sun: 3 videos/day
Total: 21 videos/week
```

### Week 2-4: Monitor Performance
```
Analyze:
- Which categories get most views?
- What quality scores correlate with engagement?
- Any upload issues?
```

### Month 2+: Scale Based on Data

**Option A: Increase to 6/day (2 per category)**
```bash
# Generate 2 from each category
python daily_3_auto.py --categories geometry geometry algebra algebra probability probability
```

**Option B: Add More Categories (5/day)**
```bash
# 5 different categories daily
python daily_3_auto.py --categories geometry algebra probability physics chemistry
```

**Option C: Stay at 3/day, Optimize Quality**
```
Focus on:
- Higher quality scores (90+)
- Better thumbnails
- More engaging titles
```

**Recommendation:** Stay at 3/day for 1-2 months, optimize for quality first.

---

## 💰 Cost Breakdown

### AI Services (per day)

**Problem Generation:**
- Gemini Flash: 3 categories × 3 candidates = 9 prompts
- Cost: ~$0.001 per prompt = **$0.009/day**

**Video Script Generation:**
- Claude Sonnet: 3 scripts (with retries) = ~6-9 prompts
- Cost: ~$0.03 per script = **$0.09/day**

**Visual Validation:**
- Gemini Vision: 3 previews
- Cost: ~$0.00001 per image = **$0.00003/day**

**Total daily cost:** ~$0.10/day = **$3/month** for 90 videos 🎉

---

## 🎯 Success Metrics

### Quality Targets

- **Problem score:** 70+ (aim for 80+)
- **Video approval rate:** 50%+ (aim for 70%+)
- **Generation time:** <15 min/day
- **Upload success:** 100%

### YouTube Targets (Month 1)

- **Views/video:** 500+ (shorts algorithm boost)
- **Watch time:** 40+ seconds average
- **CTR:** 5%+ (thumbnail effectiveness)
- **Engagement:** 2%+ (likes + comments)

---

## 🔧 Troubleshooting

### Low Approval Rate (<50%)

**Problem:** Too many videos failing validation

**Solutions:**
1. Check problem quality scores (should be 70+)
2. Review failure logs: `logs/manim_shorts.log`
3. Lower min_code_score in `supervisor_agent.py` (from 70 to 65)
4. Generate more candidates: edit `daily_3_auto.py` line 54 (increase from 3 to 5)

### Videos Take Too Long (>20 min)

**Problem:** Parallel rendering slow

**Solutions:**
1. Reduce preview quality (use `-ql` instead of `-qh`)
2. Check system resources (RAM, CPU)
3. Reduce workers: `generate_batch_parallel(..., workers=2)`

### Upload Failures

**Problem:** Videos not uploading to YouTube

**Solutions:**
1. Check `token.pickle` exists (OAuth credentials)
2. Verify YouTube API quota not exceeded
3. Run manual upload: `python upload_all_videos.py`
4. Check video file exists in `output/videos/`

---

## 📝 Category Rotation Strategy

### Option 1: Fixed Daily (Current)
```
Every day: geometry, algebra, probability
```
**Pros:** Consistent, simple
**Cons:** Repetitive for subscribers

### Option 2: Weekly Rotation
```
Mon: geometry, algebra, probability
Tue: physics, chemistry, number_theory
Wed: combinatorics, logic_puzzles, geometry
Thu: algebra, probability, physics
Fri: chemistry, number_theory, combinatorics
Sat: logic_puzzles, geometry, algebra
Sun: probability, physics, chemistry
```
**Pros:** More variety
**Cons:** More complex scheduling

### Option 3: Performance-Based
```python
# Track which categories perform best
# Rotate based on last 7 days' analytics
# Favor high-engagement categories
```
**Pros:** Data-driven optimization
**Cons:** Requires analytics integration

**Recommendation:** Start with Option 1, move to Option 2 after Week 2.

---

## 📞 Quick Commands

```bash
# Standard daily run (default categories)
python daily_3_auto.py

# Custom categories
python daily_3_auto.py --categories physics chemistry combinatorics

# Test without upload
python daily_3_auto.py --no-upload

# Dry run preview
python daily_3_auto.py --dry-run

# Check logs
tail -f logs/manim_shorts.log

# Manual upload (if skipped earlier)
python upload_all_videos.py --privacy public
```

---

## ✅ Daily Checklist

### Morning (Optional - Automation handles this)
- [ ] Check if pipeline ran (check logs or Telegram notification)
- [ ] Verify 3 videos uploaded to YouTube
- [ ] Review video quality/thumbnails
- [ ] Add `#Shorts` tag if missing

### Weekly
- [ ] Review analytics (which categories/topics perform best)
- [ ] Check disk space (clean old files if needed)
- [ ] Monitor API costs (should be ~$0.70/week)
- [ ] Adjust categories based on performance

### Monthly
- [ ] Deep dive analytics
- [ ] Consider scaling (3 → 5 videos/day)
- [ ] Update problem generation prompts if needed
- [ ] Review and respond to top comments

---

## 🎉 Benefits vs Manual Creation

**Manual (per video):**
- Brainstorm problem: 10 min
- Write script: 15 min
- Record narration: 5 min
- Animate in Manim: 20 min
- Render + upload: 10 min
- **Total: ~60 min/video**
- **3 videos: 180 min (3 hours)**

**Automated (3 videos):**
- Start script: 5 seconds
- Wait for completion: 12-15 min
- **Total: ~12-15 min for 3 videos**

**Time saved: ~165 minutes/day = 19 hours/week** ⏰

---

**End of Guide**

*Last Updated: May 29, 2026*
