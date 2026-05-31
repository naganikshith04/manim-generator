# Quick Command Reference

## 🚀 Daily Workflow

```bash
# Generate videos for all categories
python daily_batch_all_categories.py

# Upload with AI-optimized titles (default)
python upload_all_videos.py

# Upload to make videos public
python upload_all_videos.py --privacy public
```

---

## 🎬 Video Generation

### Single Video
```bash
python generate_supervised.py
```

### Batch by Category
```bash
python generate_by_category.py geometry 5
python generate_by_category.py dsa 3
python generate_by_category.py physics 2
```

### Parallel Processing
```bash
python generate_supervised_parallel.py 4  # 4 parallel workers
```

### All Categories (Daily Batch)
```bash
python daily_batch_all_categories.py
```

---

## 📤 YouTube Upload

### With AI Metadata (Default)
```bash
# Upload with AI-generated titles
python upload_all_videos.py

# Dry run (preview without uploading)
python upload_all_videos.py --dry-run

# Set privacy level
python upload_all_videos.py --privacy public
python upload_all_videos.py --privacy unlisted
python upload_all_videos.py --privacy private
```

### Without AI Metadata
```bash
# Use basic database titles
python upload_all_videos.py --no-ai
```

---

## 🧪 Testing & Development

### Test AI Metadata Generator
```bash
python src/youtube_metadata_generator.py
# Output saved to: test_metadata.json
```

### Test Single Problem Generation
```bash
python src/problem_generator.py
```

### Validate Generated Content
```bash
python src/quality_validator.py
```

---

## 📊 Problem Management

### Curate New Problems
```bash
python problem_curator.py
```

### Generate DSA Problems
```bash
python src/problem_generator.py --category dsa --count 10
```

---

## 🔄 Automation

### Run Daily Batch (Automated)
```bash
# Windows
run_daily_automation.bat

# Or manually
python daily_batch_all_categories.py
```

### Auto-generate & Upload (All-in-one)
```bash
auto_generate_and_upload.bat
```

---

## 🎨 Manim Rendering

### Render All Videos
```bash
python render_all.py
```

### Render Single Script
```bash
python render_script.py output/scripts/problem_001.py
```

---

## 📝 File Locations

```
data/
├── problems.json           # All problems database
├── generated_problems.json # AI-generated problems
└── used_problems.json      # Problems already used

output/
├── videos/                 # Rendered MP4 files
├── scripts/                # Generated Manim scripts
├── audio/                  # Generated narration
└── uploaded_videos.json    # Upload tracking
```

---

## 🛠️ Common Tasks

### Clear Test Files
```bash
del test_metadata.json
del token.pickle  # Reset YouTube auth
```

### Check Configuration
```bash
# View settings
python -c "from config import settings; print(settings.AI_MODEL)"
```

### View Problem Stats
```bash
python -c "import json; data=json.load(open('data/problems.json')); print(f'Total: {len(data)} problems')"
```

---

## 🐛 Troubleshooting

### YouTube Auth Issues
```bash
# Delete token and re-authenticate
del token.pickle
python src/youtube_uploader.py
```

### Check Dependencies
```bash
pip install -r requirements.txt
```

### Test AI Connection
```bash
python src/ai_agents.py
```

---

## 📚 Documentation

- **[Main README](README.md)** - Project overview
- **[AI Metadata](AI-METADATA-GENERATION.md)** - YouTube title generation
- **[DSA Integration](DSA-INTEGRATION-SUMMARY.md)** - Algorithm problems
- **[Daily Automation](DAILY-AUTOMATION.md)** - Batch processing
- **[YouTube Setup](YOUTUBE-CHANNEL-SETUP.md)** - Channel configuration

---

## ⚡ Quick Tips

1. **Always use `--dry-run` first** before uploading
2. **AI metadata is enabled by default** for better CTR
3. **Daily batch runs all categories** at once
4. **Check `logs/` folder** for detailed execution logs
5. **Test metadata generation** before bulk uploads

---

## 🎯 Recommended Workflow

```bash
# 1. Generate videos (morning)
python daily_batch_all_categories.py

# 2. Review generated videos
# Check output/videos/ folder

# 3. Test upload (preview)
python upload_all_videos.py --dry-run

# 4. Upload for real
python upload_all_videos.py --privacy unlisted

# 5. Schedule publishing
# Use YouTube Studio to schedule Shorts
```

---

**Last Updated:** May 31, 2026  
**Version:** 2.0 (with AI Metadata)
