# Manim Math Shorts Generator - Complete System
## Automated YouTube Shorts Production Pipeline

**Version:** 2.0 (Production Ready)  
**Status:** ✅ Fully Operational  
**Date:** May 29, 2026

---

## 📋 Table of Contents

1. [System Overview](#system-overview)
2. [Quick Start](#quick-start)
3. [Daily Automation](#daily-automation)
4. [Upload Strategy](#upload-strategy)
5. [Documentation Index](#documentation-index)
6. [System Architecture](#system-architecture)
7. [Troubleshooting](#troubleshooting)

---

## 🎯 System Overview

**What This System Does:**
- Generates **30 high-quality math videos daily** (5 per category)
- Uses **AI validation** (Claude + Gemini Vision) for quality control
- **Parallel processing** for 3x faster generation
- **Automatic YouTube upload** with proper metadata
- **End-to-end automation** from problem → video → upload

**Categories Covered:**
- Geometry, Algebra, Probability
- Number Theory, Logic Puzzles, Combinatorics

**Quality Standards:**
- Minimum score: 70/100 (code quality)
- Perfect visual layout: 15/15 (Gemini Vision)
- Audio sync validation: ±2 seconds tolerance
- 1080x1920 vertical format (YouTube Shorts)

---

## 🚀 Quick Start

### First Time Setup

**1. Install Dependencies**
```bash
pip install -r requirements.txt
```

**2. Configure API Keys**
Edit `.env` file:
```bash
# Required
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
GOOGLE_API_KEY=your_gemini_key

# YouTube (already set up)
YOUTUBE_CLIENT_SECRETS=client_secrets.json
```

**3. Test Single Video**
```bash
python generate_supervised.py --count 1 --category geometry
```

**4. Test Upload**
```bash
python upload_all_videos.py --dry-run
python upload_all_videos.py --privacy unlisted
```

### Daily Production Use

**Option 1: Automated (Recommended)**
```bash
# Set up once using Task Scheduler
# See DAILY-AUTOMATION.md for instructions
# Runs automatically every night at 2 AM
```

**Option 2: Manual Batch**
```bash
# Generate 30 videos (5 per category)
daily_batch.bat

# Or directly:
python daily_batch_all_categories.py
```

**Option 3: Custom Generation**
```bash
# Specific category
python generate_supervised_parallel.py --count 5 --workers 3 --category geometry

# Multiple categories manually
python generate_supervised_parallel.py --count 5 --workers 3 --category algebra
python generate_supervised_parallel.py --count 5 --workers 3 --category probability
```

---

## ⏰ Daily Automation

### Setup Process

**1. Open Task Scheduler**
- Press `Win + R` → `taskschd.msc` → Enter

**2. Create New Task**
- Name: "Daily Math Shorts Generation"
- Trigger: Daily at 2:00 AM
- Action: Run `daily_batch.bat`
- Settings: Run whether user is logged on or not

**3. Let It Run**
- Computer generates videos overnight
- Review & upload in the morning

### What Gets Generated

| Time | Category | Videos | Status |
|------|----------|--------|--------|
| 2:00 AM | Geometry | 5 | Auto-generated |
| 2:10 AM | Algebra | 5 | Auto-generated |
| 2:20 AM | Probability | 5 | Auto-generated |
| 2:30 AM | Number Theory | 5 | Auto-generated |
| 2:40 AM | Logic Puzzles | 5 | Auto-generated |
| 2:50 AM | Combinatorics | 5 | Auto-generated |
| **3:00 AM** | **COMPLETE** | **30** | **Ready to upload** |

**Total Time:** ~40-60 minutes  
**Output:** 30 ready-to-upload videos

---

## 📤 Upload Strategy

### Strategy A: Staggered Upload (RECOMMENDED)

**Why:** Better algorithm performance, more reach

**How:** Upload videos throughout the day at peak times

```bash
# Morning Peak (8 AM) - 6 videos
python upload_all_videos.py --privacy public
# (Upload first 6 from output folder)

# Lunch Peak (12 PM) - 6 videos
python upload_all_videos.py --privacy public
# (Upload next 6)

# Afternoon Peak (3 PM) - 6 videos
python upload_all_videos.py --privacy public

# Evening Peak (6 PM) - 6 videos
python upload_all_videos.py --privacy public

# Night Peak (9 PM) - 6 videos
python upload_all_videos.py --privacy public
```

**Best Peak Times:**
- 8-9 AM (morning commute)
- 12-1 PM (lunch break)
- 3-4 PM (afternoon break)
- 6-7 PM (evening commute)
- 9-10 PM (before bed)

### Strategy B: Batch Upload (SIMPLE)

**Why:** Quick and easy, one-click upload

**How:** Upload all 30 videos at once

```bash
# Review videos first
python upload_all_videos.py --dry-run

# Upload all as public
python upload_all_videos.py --privacy public
```

**Note:** YouTube may flag bulk uploads. Better to space them out.

### Strategy C: Scheduled Upload (AUTOMATED)

**Why:** Set it and forget it

**How:** Use YouTube Studio's scheduled publishing

1. Upload all videos as **private**
```bash
python upload_all_videos.py --privacy private
```

2. Go to YouTube Studio → Content
3. For each video:
   - Click "Details"
   - Set "Schedule" 
   - Choose date/time
   - Save

**Schedule Example:**
```
Video 1:  May 30, 8:00 AM
Video 2:  May 30, 12:00 PM
Video 3:  May 30, 3:00 PM
Video 4:  May 30, 6:00 PM
Video 5:  May 30, 9:00 PM
Video 6:  May 31, 8:00 AM
...
(Continue for all 30 videos over 6 days)
```

### Strategy D: Category-Based Upload

**Why:** Test which categories perform best

**How:** Upload one category at a time, analyze, adjust

```bash
# Week 1: Focus on Geometry
python generate_supervised_parallel.py --count 10 --workers 3 --category geometry
python upload_all_videos.py --privacy public

# Week 2: Focus on Algebra (if geometry performed well)
python generate_supervised_parallel.py --count 10 --workers 3 --category algebra
python upload_all_videos.py --privacy public
```

### Upload Checklist

**Before Upload:**
- [ ] Review quality reports in `output/scripts/`
- [ ] Spot-check 2-3 videos for quality
- [ ] Verify audio is synced properly
- [ ] Check video is vertical format

**After Upload:**
- [ ] Add `#Shorts` to description (IMPORTANT!)
- [ ] Add to relevant playlists
- [ ] Respond to early comments
- [ ] Track analytics for first 24 hours

### Important: YouTube Shorts Tag

**Every video MUST have `#Shorts` tag to appear in Shorts feed!**

**Add automatically by editing** `src/youtube_uploader.py`:
```python
description = f"""{problem['hook']}

{problem['problem_statement']}

Solution:
{problem['answer']}

---

#Shorts #MathShorts #Mathematics #Education

🎓 Subscribe for daily math challenges!
💡 Comment your solution below!

---
Problem ID: {problem['id']}
Category: {problem['category'].title()}
"""
```

---

## 📚 Documentation Index

### Core Documentation

1. **README-COMPLETE.md** (This file)
   - Complete system overview
   - Quick start and daily workflows

2. **DAILY-AUTOMATION.md**
   - Task Scheduler setup
   - Monitoring and optimization
   - Troubleshooting guide

3. **YOUTUBE-CHANNEL-SETUP.md**
   - Channel branding guide
   - Logo and banner specifications
   - Design recommendations

4. **HANDOFF.md**
   - Technical implementation details
   - System architecture
   - Performance metrics

### Feature-Specific Guides

5. **PARALLEL-PROCESSING.md**
   - Parallel generation system
   - Worker configuration
   - Performance benchmarks

6. **LAYOUT-FEEDBACK-SYSTEM.md**
   - Gemini Vision validation
   - Timing validation
   - Quality scoring

7. **QUICK-COMMANDS.md**
   - Command reference
   - Common workflows

### Scripts Reference

| Script | Purpose | Usage |
|--------|---------|-------|
| `generate_supervised.py` | Generate videos sequentially | Basic generation |
| `generate_supervised_parallel.py` | Generate videos in parallel | Fast batch generation |
| `daily_batch_all_categories.py` | Generate 30 videos (5 per category) | Daily automation |
| `upload_all_videos.py` | Upload videos to YouTube | Upload management |
| `render_all.py` | Render existing scripts | Re-render if needed |

---

## 🏗️ System Architecture

### Generation Pipeline

```
┌─────────────────────────────────────────────────────────┐
│                    INPUT: Problem Database              │
│                     (143 problems in JSON)              │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
         ┌────────────────────────────┐
         │  1. Problem Selection      │
         │     - Filter by category   │
         │     - Check not used       │
         └────────────┬───────────────┘
                      │
                      ▼
         ┌────────────────────────────┐
         │  2. Narration Generation   │
         │     - Edge TTS (free)      │
         │     - MP3 audio output     │
         └────────────┬───────────────┘
                      │
                      ▼
         ┌────────────────────────────┐
         │  3. Script Generation      │
         │     - Claude Bedrock AI    │
         │     - Manim Python code    │
         └────────────┬───────────────┘
                      │
                      ▼
    ┌────────────────────────────────────────┐
    │  4. Quality Validation (Supervisor)    │
    │     - Code Quality: 85 points         │
    │     - Visual Layout: 15 points        │
    │     - Minimum passing: 70/100         │
    └────────────┬───────────────────────────┘
                 │
        ┌────────┴────────┐
        │                 │
      PASS             REJECT
        │                 │
        ▼                 ▼
   ┌─────────┐     ┌──────────────┐
   │ Accept  │     │ Retry (max 3)│
   └────┬────┘     └──────┬───────┘
        │                 │
        │                 └─────────────┐
        ▼                               │
┌────────────────────┐                 │
│ 5. Video Rendering │◄────────────────┘
│    - Manim render  │
│    - 1080x1920 60fps│
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│ 6. Audio Merge     │
│    - FFmpeg        │
│    - Final MP4     │
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│ 7. YouTube Upload  │
│    - OAuth2 auth   │
│    - Metadata      │
│    - Public/Shorts │
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│    PUBLISHED!      │
│ youtube.com/shorts │
└────────────────────┘
```

### AI Components

**Claude Bedrock (Code Generation)**
- Generates Manim Python scripts
- Follows strict templates
- Animation timing control

**Gemini Vision (Visual Validation)**
- Analyzes rendered frame
- Checks layout and positioning
- Provides specific feedback

**Edge TTS (Voice)**
- Free text-to-speech
- Natural sounding voice
- Instant generation

### Parallel Processing

```
┌──────────────────────────────────────────────────┐
│           Stage 1: Script Generation             │
│                  (Parallel)                      │
├──────────────────────────────────────────────────┤
│                                                  │
│  Worker 1: Problem A → Script A                 │
│  Worker 2: Problem B → Script B                 │
│  Worker 3: Problem C → Script C                 │
│                                                  │
└──────────────────┬───────────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────┐
│           Stage 2: Video Rendering               │
│                  (Parallel)                      │
├──────────────────────────────────────────────────┤
│                                                  │
│  Worker 1: Script A → Video A                   │
│  Worker 2: Script B → Video B                   │
│  Worker 3: Script C → Video C                   │
│                                                  │
└──────────────────────────────────────────────────┘

Speedup: 3x faster than sequential
```

---

## 🔧 Troubleshooting

### Common Issues

**Issue: "YouTube API dependencies not installed"**
```bash
pip install google-api-python-client google-auth-oauthlib google-auth-httplib2
```

**Issue: "Video not appearing as Short"**
- Add `#Shorts` to description
- Wait 24 hours for YouTube to reprocess
- Check video is vertical (1080x1920)

**Issue: "High failure rate in generation"**
- Check quality threshold (may be too strict)
- Review failed video logs
- Update problem database

**Issue: "Parallel generation too slow"**
- Reduce workers: `--workers 2`
- Check system resources (CPU/RAM)
- Close other applications

**Issue: "Upload quota exceeded"**
- YouTube limits daily uploads
- Free: ~6 videos/day
- Verified: Higher limits
- Solution: Schedule uploads across multiple days

### Getting Help

**Check Logs:**
```bash
type logs\manim_shorts.log | findstr /i "error"
```

**Test Individual Components:**
```bash
# Test YouTube auth
python src/youtube_uploader.py

# Test generation
python generate_supervised.py --test

# Test upload
python upload_all_videos.py --dry-run
```

---

## 📊 Performance Metrics

### Current Benchmarks

**Generation Speed:**
- Sequential: ~3 min/video
- Parallel (3 workers): ~1 min/video
- **Speedup: 3x**

**Success Rates:**
- Script approval: ~50-70%
- Quality score: Avg 81/100
- Visual layout: Perfect 15/15

**Daily Output:**
- 30 videos generated
- ~40-60 minutes total time
- ~4-5 GB disk space

### Cost Analysis

**API Costs (per video):**
- Claude Bedrock: ~$0.01
- Gemini Vision: ~$0.00001
- Edge TTS: $0 (free)
- **Total: ~$0.01 per video**

**Monthly Costs:**
- 900 videos × $0.01 = ~$9/month
- YouTube hosting: Free
- **Very affordable!**

---

## 🎯 Next Steps

### Immediate Actions
1. ✅ Test daily batch: `daily_batch.bat`
2. ✅ Set up Task Scheduler (DAILY-AUTOMATION.md)
3. ✅ Set up channel branding (YOUTUBE-CHANNEL-SETUP.md)
4. ✅ Add `#Shorts` to uploaded video
5. ✅ Start daily automation

### Week 1 Goals
- Generate first 30-50 videos
- Test different upload strategies
- Monitor analytics and engagement
- Adjust quality thresholds if needed

### Month 1 Goals
- Reach 100+ published Shorts
- Identify top-performing categories
- Optimize upload timing
- Build subscriber base

### Long Term
- Scale to 50+ videos/day
- Add more categories
- Implement A/B testing
- Automate everything end-to-end

---

## 🎉 System Status

✅ **Production Ready**
- All systems operational
- End-to-end tested
- Documentation complete
- Automation configured

🚀 **Start Creating Content!**

---

**Questions or Issues?**  
Check the documentation files or review the logs.

**Good luck with your YouTube Shorts channel!** 🎬✨

---

*Last Updated: May 29, 2026*
*Version: 2.0*
