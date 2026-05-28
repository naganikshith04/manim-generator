# 🚀 Quick Command Reference

**Last Updated:** May 28, 2026 (After Documentation Consolidation)

---

## 📹 Video Generation

### Generate Videos (AI-Powered)

```bash
# Generate 5 videos (random categories)
python generate_supervised.py --count 5

# Generate geometry videos only
python generate_supervised.py --count 3 --category geometry

# Generate by specific category
python generate_by_category.py --category physics --count 5

# Skip rendering (script generation only)
python generate_supervised.py --count 5 --no-render
```

### Daily Automation

```bash
# Generate 20 videos (10 math + 10 physics)
python daily_all.py

# Math videos only
python daily_math.py

# Physics videos only
python daily_physics.py
```

---

## 🎬 Rendering

### Manual Rendering

```bash
# Render specific script
python -m manim -ql output/scripts/geo_001.py GeoClassName

# Quality options:
# -ql  = Low quality (480p, fast)
# -qm  = Medium quality (720p)
# -qh  = High quality (1080p, production)
# -pql = Preview + low quality
```

### Batch Rendering

```bash
# Render all scripts in output/scripts/
python render_all.py
```

---

## 📤 YouTube Upload

```bash
# Upload all videos
python upload_all_videos.py

# Upload as unlisted
python upload_all_videos.py --privacy unlisted

# Upload as private
python upload_all_videos.py --privacy private
```

---

## 🎯 Problem Management

```bash
# Generate new problems with AI
python problem_curator.py --generate 10 --category geometry

# View problem statistics
python problem_curator.py --stats

# Validate problems JSON
python -c "import json; json.load(open('data/problems.json'))"
```

---

## 🤖 Full Automation (Windows)

```bash
# Complete pipeline: Generate → Render → Upload
auto_generate_and_upload.bat

# Daily automation only
run_daily_automation.bat

# Quick start
quickstart.bat
```

---

## 🧹 Maintenance

```bash
# Cleanup project (remove old files)
python cleanup_project.py

# Run comprehensive tests
python test_after_cleanup.py

# Reset used problems
echo {"used_ids": []} > data/used_problems.json
```

---

## 🎙️ Voice Testing

```bash
# Test voice generation
python src/voice_generator_free.py

# Test Edge TTS service
python -c "from src.edge_tts_service import EdgeTTSService; s = EdgeTTSService(); print('Voice OK')"
```

---

## 📊 Project Information

```bash
# Check Python version
python --version

# Check Manim version
python -m manim --version

# List all scripts
dir output\scripts\*.py /b

# List all videos
dir output\videos\*.mp4 /b

# Check logs
type logs\latest.log
```

---

## ⚙️ Configuration

```bash
# View environment variables
type .env

# Edit settings
notepad config\settings.py

# View available categories
python -c "import json; d=json.load(open('data/problems.json')); cats=set(p['category'] for p in d); print('\n'.join(sorted(cats)))"
```

---

## 🔧 Development

```bash
# Install/update dependencies
pip install -r requirements.txt

# Upgrade key packages
pip install --upgrade manim manim-voiceover edge-tts

# Clear cache
rmdir /s /q media\voiceovers
rmdir /s /q __pycache__
```

---

## 📁 File Operations

```bash
# View project structure
tree /F /A

# Count problems
python -c "import json; print(len(json.load(open('data/problems.json'))))"

# View archive
dir docs\archive\*.md /b

# Open README
notepad README.md
```

---

## 🎯 Most Used Commands

### Typical Daily Workflow

```bash
# 1. Generate scripts (15 min)
python generate_supervised.py --count 5 --no-render

# 2. Review quality reports in output/scripts/

# 3. Render best videos (2-3 hours)
python render_all.py

# 4. Upload to YouTube
python upload_all_videos.py --privacy unlisted
```

### Quick Single Video

```bash
# 1. Copy template
copy VIDEO_TEMPLATE.py my_video.py

# 2. Edit my_video.py with your content

# 3. Render
python -m manim -ql my_video.py MyVideoClass
```

### Full Automation (Set & Forget)

```bash
# Everything in one command
auto_generate_and_upload.bat

# Or schedule with Windows Task Scheduler:
# - Daily at 2 AM
# - Run: auto_generate_and_upload.bat
```

---

## 🆘 Troubleshooting Commands

```bash
# Test imports
python -c "from src import ai_agents; print('OK')"

# Check data files
python -c "import json; json.load(open('data/problems.json')); print('JSON OK')"

# Verify Edge TTS
python -c "import edge_tts; print('Edge TTS OK')"

# Check Manim
python -m manim --version

# Full test suite
python test_after_cleanup.py
```

---

## 📚 Available Scripts Summary

### Core Generation Scripts (8)
1. **generate_supervised.py** - Main AI generator with quality control
2. **generate_by_category.py** - Generate videos by category
3. **daily_all.py** - Daily batch (math + physics)
4. **daily_math.py** - Math videos only
5. **daily_physics.py** - Physics videos only
6. **render_all.py** - Batch render all scripts
7. **upload_all_videos.py** - YouTube upload automation
8. **problem_curator.py** - Problem management

### Utilities (3)
1. **cleanup_project.py** - Project cleanup
2. **test_after_cleanup.py** - Test suite
3. **VIDEO_TEMPLATE.py** - Template for new videos

### Batch Files (3)
1. **auto_generate_and_upload.bat** - Full pipeline
2. **run_daily_automation.bat** - Daily generation
3. **quickstart.bat** - Quick setup

---

## 🎓 Examples

### Generate 10 Geometry Videos
```bash
python generate_supervised.py --count 10 --category geometry
```

### Render Single Script
```bash
python -m manim -qh output/scripts/geo_005.py GeometryVideo
```

### Create Custom Video
```bash
copy VIDEO_TEMPLATE.py circle_area.py
# Edit circle_area.py
python -m manim -ql circle_area.py CircleArea
```

### Upload with Custom Settings
```bash
python upload_all_videos.py --privacy unlisted --category 28
# Category 28 = Science & Technology
```

---

## 💡 Pro Tips

**Fastest Workflow:**
```bash
# Generate scripts only (no rendering)
python generate_supervised.py --count 10 --no-render

# Review output/scripts/ folder

# Render only the best ones manually
python -m manim -qh output/scripts/best_script.py BestVideo
```

**Batch Everything:**
```bash
# One command does it all
auto_generate_and_upload.bat
```

**Test Before Production:**
```bash
# Always test with -ql (low quality) first
python -m manim -ql script.py ClassName

# Once satisfied, render high quality
python -m manim -qh script.py ClassName
```

---

## 📖 Full Documentation

For complete guides, see **README.md** - contains everything:
- Installation
- Configuration
- Usage examples
- Adding problems
- Voice setup
- Troubleshooting
- FAQ

```bash
# Read the comprehensive guide
notepad README.md
```

---

**All set! Choose your command and start creating videos! 🎬**
