# Quick Command Reference

## 🎬 Video Generation (Updated May 27, 2026)

### Create New Video (Recommended Method)

```bash
# 1. Copy the template
cp VIDEO_TEMPLATE.py my_new_video.py

# 2. Edit the file (add your content)
# - Change class name
# - Update voiceover text
# - Add animations

# 3. Render with audio
python -m manim -ql my_new_video.py MyVideoClass

# 4. Output will be in:
# media/videos/my_new_video/1920p15/MyVideoClass.mp4
```

### Render Quality Options

```bash
# Low quality (fast, for testing) - 480p, 15fps
python -m manim -ql script.py ClassName

# Medium quality - 720p, 30fps
python -m manim -qm script.py ClassName

# High quality (final) - 1080p, 60fps
python -m manim -qh script.py ClassName

# With preview (opens video after rendering)
python -m manim -pql script.py ClassName
```

### Example Videos (Working Templates)

```bash
# Geometry - Square in Circle
python -m manim -ql generate_geo_001.py SquareInCircle

# Chemistry - Graphene Atom Count
python -m manim -ql chem_002_voiceover.py GrapheneAtomCountVoiceover

# Test template
python -m manim -ql VIDEO_TEMPLATE.py VideoTemplate
```

---

## 🧪 Testing

### Test Edge TTS Service

```bash
cd /mnt/c/Users/nagan/OneDrive/Desktop/projects/manim-generator
./venv/Scripts/python.exe test_edge_simple.py
```

### Test Manim Setup

```bash
python -m manim -ql test_manim_voiceover.py QuickTest
```

### Test Audio Sync

```bash
python audio_sync_integration.py --test
```

---

## 🔧 Development

### Install Dependencies

```bash
# Activate virtual environment
cd /mnt/c/Users/nagan/OneDrive/Desktop/projects/manim-generator
source venv/bin/activate  # Linux/WSL
# OR
./venv/Scripts/activate   # Windows

# Install packages
pip install manim-voiceover edge-tts pydub
```

### Clear Cache (if needed)

```bash
# Clear audio cache
rm -rf media/voiceovers/*

# Clear video cache
rm -rf media/videos/*
```

---

## 📁 File Structure

```
manim-generator/
├── VIDEO_TEMPLATE.py          # ⭐ Use this for new videos
├── VIDEO_GENERATION_RULES.md  # Complete guide
├── COMMANDS.md                 # This file
│
├── src/
│   ├── edge_tts_service.py    # Edge TTS integration
│   ├── narration_generator_v2.py
│   └── audio_sync_generator.py
│
├── media/
│   ├── voiceovers/             # Cached audio files
│   └── videos/                 # Rendered videos
│
├── data/
│   └── problems.json           # 128 problems database
│
└── examples/ (generated videos)
    ├── generate_geo_001.py
    ├── chem_002_voiceover.py
    └── prob_001_script.py
```

---

## 🎙️ Voice Options

Change voice in your script:

```python
# Female US (default)
service = EdgeTTSService(voice='female_us')

# Male US
service = EdgeTTSService(voice='male_us')

# British Female
service = EdgeTTSService(voice='female_uk')

# British Male
service = EdgeTTSService(voice='male_uk')

# Australian Female
service = EdgeTTSService(voice='female_au')

# Australian Male
service = EdgeTTSService(voice='male_au')
```

---

## 📊 Problem Database

### Search for problems

```bash
# View all categories
cat data/problems.json | grep '"category"' | sort -u

# Find specific category
python3 -c "
import json
with open('data/problems.json') as f:
    problems = [p for p in json.load(f) if p.get('category') == 'chemistry']
    for p in problems[:5]:
        print(f'{p[\"id\"]:20} - {p[\"title\"]}')
"
```

### Available categories:
- geometry (30+ problems)
- probability (20+ problems)
- algebra (15+ problems)
- physics (20+ problems)
- chemistry (15+ problems)
- number_theory (10+ problems)
- combinatorics (10+ problems)
- logic_puzzles (8+ problems)

---

## 🚀 Batch Generation

### Generate multiple videos

```bash
# Method 1: Use subagent (recommended)
# Ask the agent: "Generate 5 videos from different categories"

# Method 2: Loop (manual)
for category in geometry probability algebra physics chemistry; do
    python -m manim -ql "generate_${category}.py" VideoClass
done
```

---

## 📤 Output Locations

### Generated videos

```bash
# Manim output
media/videos/{script_name}/1920p15/{ClassName}.mp4

# Copied to OpenClaw media (for sending)
~/.openclaw/media/{problem_id}.mp4
```

### Audio files

```bash
# Cached voiceovers (auto-reused)
media/voiceovers/{hash}.mp3

# Cache info
media/voiceovers/cache.json
```

### Subtitles (auto-generated)

```bash
media/videos/{script_name}/1920p15/{ClassName}.srt
```

---

## ⚠️ Common Issues

### "SoX not found" warning
**Safe to ignore.** SoX is optional and not needed for our workflow.

### Video has no audio
**Solution:** Make sure you're using `VoiceoverScene`, not `Scene`:
```python
class MyVideo(VoiceoverScene):  # ✅ Correct
    def construct(self):
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        # ...
```

### Import errors
**Solution:**
```bash
pip install manim-voiceover edge-tts pydub
```

### Path errors
**Solution:** Run from project root:
```bash
cd /mnt/c/Users/nagan/OneDrive/Desktop/projects/manim-generator
python -m manim -ql script.py ClassName
```

---

## 📚 Documentation

- `VIDEO_GENERATION_RULES.md` - Complete generation guide
- `AUDIO-SYNC-GUIDE.md` - Audio synchronization details
- `RESEARCH_AUDIO_SYNC.md` - Community research findings
- `README.md` - Project overview

---

## 🎯 Quick Start Checklist

- [ ] `cd /mnt/c/Users/nagan/OneDrive/Desktop/projects/manim-generator`
- [ ] `cp VIDEO_TEMPLATE.py my_video.py`
- [ ] Edit `my_video.py` (change class name, add content)
- [ ] `python -m manim -ql my_video.py MyVideoClass`
- [ ] Check output: `media/videos/my_video/1920p15/MyVideoClass.mp4`
- [ ] ✅ Video has audio narration!

---

**Last Updated:** May 27, 2026  
**Default:** All videos now use VoiceoverScene + EdgeTTSService

---

## 📂 Category-Based Generation

### Generate by Category (NEW)

```bash
# Generate 5 geometry videos with audio
python generate_by_category.py --category geometry --count 5

# Generate 3 probability videos
python generate_by_category.py --category probability --count 3

# High quality chemistry videos
python generate_by_category.py --category chemistry --count 5 --quality qh
```

### Available Categories

Run this to see all categories:
```bash
python generate_by_category.py --category invalid
# Shows list of available categories
```

Categories include:
- `geometry` (30+ problems)
- `probability` (20+ problems)
- `algebra` (15+ problems)
- `physics` (20+ problems)
- `chemistry` (15+ problems)
- `number_theory` (10+ problems)
- `combinatorics` (10+ problems)
- `logic_puzzles` (8+ problems)

### Options

```bash
--category CATEGORY    # Required: Category name
--count COUNT          # Optional: Number of videos (default: 5)
--quality QUALITY      # Optional: ql/qm/qh (default: ql)
```

### Examples

```bash
# 10 geometry videos, low quality (fast)
python generate_by_category.py --category geometry --count 10 --quality ql

# 3 physics videos, high quality (slow but best)
python generate_by_category.py --category physics --count 3 --quality qh

# All available algebra problems
python generate_by_category.py --category algebra --count 100
```

### Output

Videos are saved to:
```
media/videos/generated_{problem_id}/1920p15/Video_{problem_id}.mp4
```

### Migration from Old Command

**OLD (no audio):**
```bash
python generate_supervised.py --count 5 --category geometry --no-render
```

**NEW (with audio):**
```bash
python generate_by_category.py --category geometry --count 5
```

