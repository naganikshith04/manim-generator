# Daily Automation Guide
## Generate 5 Videos from Each Category Every Day

**Total:** 30 videos per day (6 categories × 5 videos)

---

## 🚀 Quick Start

### Option 1: Manual Run (Recommended for Testing)

**Windows:**
```bash
daily_batch.bat
```

**Or directly:**
```bash
python daily_batch_all_categories.py
```

This will:
1. Generate 5 videos from each category in sequence
2. Ask if you want to upload to YouTube
3. Upload all videos at once (if confirmed)

---

## ⏰ Automated Daily Schedule

### Windows Task Scheduler Setup

**1. Open Task Scheduler**
- Press `Win + R`
- Type `taskschd.msc`
- Press Enter

**2. Create New Task**
- Click "Create Task" (not "Create Basic Task")
- Name: "Daily Math Shorts Generation"
- Description: "Generate 30 math shorts videos daily"

**3. Triggers Tab**
- Click "New..."
- Begin the task: "On a schedule"
- Settings: Daily
- Start time: Choose your preferred time (e.g., 2:00 AM)
- Recur every: 1 days
- Enabled: ✓

**4. Actions Tab**
- Click "New..."
- Action: "Start a program"
- Program/script: `C:\Windows\System32\cmd.exe`
- Arguments: `/c "cd /d C:\Users\nagan\OneDrive - Nanyang Technological University\Desktop\projects\manim-shorts-generator\manim-generator && daily_batch.bat"`
- Start in: (leave empty)

**5. Conditions Tab**
- Uncheck "Start the task only if the computer is on AC power"
- Check "Wake the computer to run this task"

**6. Settings Tab**
- Check "Allow task to be run on demand"
- Check "Run task as soon as possible after a scheduled start is missed"
- Check "If the task fails, restart every: 10 minutes"
- Attempt to restart up to: 3 times

**7. Click OK**
- Enter your Windows password if prompted

---

## 📊 Generation Details

### Categories & Distribution

| Category | Videos/Day | Topics |
|----------|-----------|--------|
| Geometry | 5 | Shapes, angles, areas, theorems |
| Algebra | 5 | Equations, polynomials, systems |
| Probability | 5 | Chance, statistics, distributions |
| Number Theory | 5 | Primes, divisibility, modular arithmetic |
| Logic Puzzles | 5 | Riddles, paradoxes, brain teasers |
| Combinatorics | 5 | Counting, permutations, combinations |
| **TOTAL** | **30** | |

---

## ⏱️ Timing Estimates

### With 3 Workers (Parallel):

- **Per category batch:** ~5-8 minutes
- **All 6 categories:** ~30-45 minutes
- **Upload (30 videos):** ~5-10 minutes
- **Total daily time:** ~40-60 minutes

### System Requirements:
- **CPU:** Will use ~60-80% during generation
- **RAM:** ~6-8 GB recommended
- **Disk:** ~100-150 MB per video = ~4.5 GB/day

---

## 📁 Output Structure

```
output/
├── scripts/
│   ├── geometry_001.py
│   ├── algebra_001.py
│   └── ...
├── audio/
│   ├── geometry_001_narration.mp3
│   ├── algebra_001_narration.mp3
│   └── ...
└── videos/
    ├── geometry_001/
    │   └── geometry_001_final.mp4
    ├── algebra_001/
    │   └── algebra_001_final.mp4
    └── ...
```

---

## 🎯 Upload Strategy

### Option A: Upload All at Once (Default)
```bash
# After generation completes
python upload_all_videos.py --privacy public
```

### Option B: Upload Throughout Day
```bash
# Morning batch (geometry + algebra)
python generate_supervised_parallel.py --count 5 --workers 3 --category geometry
python generate_supervised_parallel.py --count 5 --workers 3 --category algebra
python upload_all_videos.py --privacy public

# Afternoon batch (probability + number_theory)
python generate_supervised_parallel.py --count 5 --workers 3 --category probability
python generate_supervised_parallel.py --count 5 --workers 3 --category number_theory
python upload_all_videos.py --privacy public

# Evening batch (logic_puzzles + combinatorics)
python generate_supervised_parallel.py --count 5 --workers 3 --category logic_puzzles
python generate_supervised_parallel.py --count 5 --workers 3 --category combinatorics
python upload_all_videos.py --privacy public
```

### Option C: Scheduled Uploads
```bash
# Generate all at night
daily_batch.bat

# Upload in morning (manual review first)
python upload_all_videos.py --dry-run  # Preview
python upload_all_videos.py --privacy public  # Upload
```

---

## 📋 Daily Checklist

### Morning Routine:
- [ ] Check if daily batch completed (check logs)
- [ ] Review quality reports in `output/scripts/`
- [ ] Preview videos in `output/videos/`
- [ ] Upload to YouTube
- [ ] Add `#Shorts` to any missing tags
- [ ] Monitor first few uploads for issues

### Weekly Maintenance:
- [ ] Review success rates (aim for >50%)
- [ ] Check disk space (clean old videos if needed)
- [ ] Update problem database if needed
- [ ] Review YouTube analytics
- [ ] Adjust generation parameters if needed

### Monthly Tasks:
- [ ] Analyze which categories perform best
- [ ] Update channel branding/thumbnails
- [ ] Review and respond to comments
- [ ] Check API quota usage
- [ ] Backup quality videos

---

## 🔧 Customization

### Change Videos per Category

Edit `daily_batch_all_categories.py`:
```python
VIDEOS_PER_CATEGORY = 5  # Change to 3, 10, etc.
```

### Change Worker Count

```python
WORKERS = 3  # Increase to 4 for faster (more CPU/RAM)
```

### Skip Categories

Comment out categories you don't want:
```python
CATEGORIES = [
    "geometry",
    "algebra", 
    # "probability",  # Skip this one
    "number_theory",
    # "logic_puzzles",  # Skip this one
    "combinatorics"
]
```

---

## 📊 Monitoring & Logs

### Check Generation Logs
```bash
# Real-time monitoring
tail -f logs/manim_shorts.log

# View recent errors
type logs\manim_shorts.log | findstr /i "error"

# Check today's results
type logs\supervised_parallel_*.json
```

### Track Success Rates
```bash
# Count successful videos
dir /s /b output\videos\*_final.mp4 | find /c ".mp4"

# Check quality scores
type output\scripts\*_quality_report.txt
```

---

## ⚠️ Troubleshooting

### Issue: Batch Takes Too Long
**Solution:** Reduce workers or videos per category
```python
WORKERS = 2
VIDEOS_PER_CATEGORY = 3
```

### Issue: High Failure Rate
**Solution:** Check logs, may need better problems in database
```bash
type logs\manim_shorts.log | findstr /i "failed"
```

### Issue: Computer Slows Down
**Solution:** Run during off-hours (2-4 AM)
- Use Task Scheduler
- Computer will complete before you wake up

### Issue: YouTube Quota Exceeded
**Solution:** YouTube has daily upload limits
- Free accounts: ~6 videos/day
- Verified accounts: Higher limits
- Solution: Upload in batches across multiple days

---

## 🎯 Optimization Tips

1. **Best Time to Run:** 2-4 AM (computer idle)
2. **Workers:** 3 is optimal for most systems
3. **Quality:** Start with 5 videos/category, increase if system handles well
4. **Storage:** Archive or delete old source files weekly
5. **Monitoring:** Check logs weekly, not daily (automation should be hands-off)

---

## 💡 Pro Tips

**Maximize Success Rate:**
- Keep problem database updated with quality problems
- Review failed videos to improve prompts
- Adjust quality threshold if too strict/lenient

**Content Strategy:**
- Post 3-5 videos per day (not all 30 at once)
- Space uploads throughout day for better algorithm performance
- Use upload queue/scheduled publishing

**Analytics:**
- Track which categories get most views
- Adjust generation ratios based on performance
- Focus on high-performing categories

---

## 📞 Command Quick Reference

```bash
# Full daily batch
python daily_batch_all_categories.py

# Single category (manual)
python generate_supervised_parallel.py --count 5 --workers 3 --category geometry

# Upload all
python upload_all_videos.py --privacy public

# Check what's ready to upload
python upload_all_videos.py --dry-run

# Monitor progress
tail -f logs/manim_shorts.log
```

---

**Estimated ROI:**
- 30 videos/day × 30 days = 900 videos/month
- Automation time: ~1 hour/day → 30 hours/month
- Manual creation: ~20 min/video → 300 hours/month
- **Time saved: 270 hours/month** ⏰

---

**End of Guide**
*Last Updated: May 29, 2026*
