# 🎬 Manim Video Generator

**Automated AI-powered educational video generation system using Manim**

Generate high-quality math, physics, and science videos with AI narration in minutes. Features built-in quality control, free voice synthesis, and one-command automation.

---

## ✨ Features

- 🤖 **AI-Powered**: Claude + Gemini for script generation and quality control
- 🎙️ **Free Voice**: Microsoft Edge TTS (no API keys needed for voice!)
- 🔄 **Self-Healing**: Auto-retry with feedback on failures
- 🌐 **Multi-Domain**: Math, Physics, Chemistry, and more
- 📊 **Quality Control**: 93.6/100 average quality score
- 🚀 **One-Command**: Complete automation from problem → video
- 📤 **YouTube Ready**: Auto-upload support

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/manim-generator.git
cd manim-generator

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file:

```bash
# AI Services (Required for script generation)
AWS_ACCESS_KEY_ID=your-aws-key
AWS_SECRET_ACCESS_KEY=your-aws-secret
AWS_REGION=us-east-1
GOOGLE_API_KEY=your-google-key

# Voice Service (FREE - no key needed!)
VOICE_SERVICE=edge-tts
EDGE_TTS_VOICE=en-US-AriaNeural

# YouTube Upload (Optional)
YOUTUBE_CLIENT_SECRETS=client_secrets.json
```

### 3. Generate Your First Video

```bash
# Generate 5 videos
python generate_supervised.py --count 5

# Daily automation (math + physics)
python daily_all.py

# Render videos
python render_all.py

# Upload to YouTube
python upload_all_videos.py
```

---

## 📖 Complete Usage Guide

### Generate Videos

#### Method 1: Automated Generation (Recommended)

```bash
# Generate by category
python generate_supervised.py --count 5 --category geometry

# Daily batch (10 math + 10 physics)
python daily_all.py

# Category-specific
python daily_math.py
python daily_physics.py
```

#### Method 2: Manual Video Creation

```bash
# 1. Copy template
cp VIDEO_TEMPLATE.py my_video.py

# 2. Edit my_video.py with your content

# 3. Render
python -m manim -ql my_video.py MyVideoClass
```

### Rendering Options

```bash
# Low quality (fast testing) - 480p
python -m manim -ql script.py ClassName

# Medium quality - 720p
python -m manim -qm script.py ClassName

# High quality (production) - 1080p
python -m manim -qh script.py ClassName

# With preview window
python -m manim -pql script.py ClassName
```

### Batch Operations

```bash
# Render all generated scripts
python render_all.py

# Upload all videos
python upload_all_videos.py --privacy unlisted

# Full pipeline
python auto_generate_and_upload.bat  # Windows
```

---

## 🎯 Adding Content

### Add New Problems

Problems are stored in `data/problems.json`. Each problem needs:

```json
{
  "id": "geometry_099",
  "category": "geometry",
  "difficulty": "medium",
  "title": "Square in Circle",
  "hook": "Can you find the area between them?",
  "problem_statement": "A square with side 4 is inscribed in a circle. What is the area between them?",
  "solution_steps": [
    "Find square diagonal: d = 4√2",
    "Circle diameter = diagonal = 4√2",
    "Circle area: π(2√2)² = 8π",
    "Square area: 16",
    "Difference: 8π - 16 ≈ 9.13"
  ],
  "answer": "Approximately 9.13 square units",
  "tags": ["geometry", "circle", "area"]
}
```

**Steps:**

1. Add problem JSON to `data/problems.json`
2. Validate JSON: `python -c "import json; json.load(open('data/problems.json'))"`
3. Generate video: `python generate_supervised.py --count 1 --category geometry`

**Required Fields:**
- `id`: Unique identifier (format: `category_###`)
- `category`: Subject area
- `title`: Short title
- `problem_statement`: The actual problem
- `answer`: Final answer

**Recommended Fields:**
- `hook`: Engaging opening question
- `solution_steps`: Array of step-by-step solution
- `difficulty`: easy/medium/hard
- `tags`: Searchable keywords

### Add New Categories

**Current Categories:**
- geometry, algebra, physics, chemistry
- probability, number_theory, combinatorics, logic_puzzles

**To Add a Category:**

1. Add problems with new category name to `data/problems.json`:
```json
{
  "id": "calculus_001",
  "category": "calculus",
  "title": "Derivative of x²",
  ...
}
```

2. Generate videos:
```bash
python generate_supervised.py --category calculus --count 5
```

That's it! The system auto-generates:
- ✅ Narration script
- ✅ Visual layout
- ✅ Audio-video sync

---

## 🎙️ Voice & Audio

### Free Voice Service (Default)

Uses Microsoft Edge TTS - **completely free, no API key needed!**

```python
# In your video script
from src.edge_tts_service import EdgeTTSService

service = EdgeTTSService(voice='female_us')
self.set_speech_service(service)
```

**Available Voices:**
- `female_us` (default) - Professional female US
- `male_us` - Professional male US  
- `female_uk` - British female
- `male_uk` - British male
- `female_au` - Australian female
- `male_au` - Australian male

### Audio-Video Sync

Audio automatically syncs with animations using `manim-voiceover`:

```python
with self.voiceover(text="Your narration here") as tracker:
    # Animations automatically sync with audio duration
    self.play(Create(circle))
```

---

## 📝 Video Structure

### Standard Template

Every video has 4 sections (30-60 seconds total):

1. **Hook** (5-10s) - Engaging opening
2. **Problem** (10-15s) - Problem statement
3. **Solution** (20-30s) - Step-by-step walkthrough  
4. **Answer** (5-10s) - Final reveal

### Required Code Structure

**⚠️ ALWAYS use `VoiceoverScene`, NEVER use `Scene`**

```python
from manim import *
from manim_voiceover import VoiceoverScene
from src.edge_tts_service import EdgeTTSService

class MyVideo(VoiceoverScene):  # ✅ CORRECT
    def construct(self):
        # Setup voice
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        # 1. Hook
        with self.voiceover(text="Can you solve this puzzle?") as tracker:
            title = Text("The Problem")
            self.play(Write(title))
        
        # 2. Problem
        with self.voiceover(text="A square with side 4...") as tracker:
            # Show problem visuals
            
        # 3. Solution
        with self.voiceover(text="Let's solve step by step") as tracker:
            # Show solution steps
            
        # 4. Answer
        with self.voiceover(text="The answer is 9.13!") as tracker:
            # Show final answer
```

### Quality Checklist

Before final render:

- [ ] Uses `VoiceoverScene` (not `Scene`)
- [ ] Has `EdgeTTSService` configured
- [ ] All 4 sections have voiceover
- [ ] Duration: 30-60 seconds
- [ ] Vertical format: 1080x1920 (optional)
- [ ] Dark background: `#1a1a1a`

---

## 🤖 Daily Automation

### Option 1: Windows Task Scheduler

```batch
# auto_generate_and_upload.bat does:
# 1. Generate 5 video scripts
# 2. Render videos
# 3. Upload to YouTube

# Run daily at 2 AM:
# 1. Open Task Scheduler
# 2. Create Basic Task
# 3. Trigger: Daily, 2:00 AM
# 4. Action: Start program
# 5. Program: C:\path\to\auto_generate_and_upload.bat
```

### Option 2: Manual Daily Workflow

```bash
# Morning: Generate scripts (15 min)
python generate_supervised.py --count 5 --no-render

# Review output/scripts/ for quality reports

# Afternoon: Render best videos (2-3 hours)
python render_all.py

# Evening: Upload
python upload_all_videos.py --privacy unlisted
```

### Option 3: Cron (Linux/Mac)

```bash
# Edit crontab
crontab -e

# Add line (runs daily at 2 AM):
0 2 * * * cd /path/to/manim-generator && ./run_daily.sh
```

---

## ⚙️ Configuration

### Environment Variables (.env)

```bash
# AI Services (Required for generation)
AWS_ACCESS_KEY_ID=your_key           # Claude via AWS Bedrock
AWS_SECRET_ACCESS_KEY=your_secret
AWS_REGION=us-east-1
GOOGLE_API_KEY=your_key              # Gemini for quality control

# Voice (FREE - already works!)
VOICE_SERVICE=edge-tts
EDGE_TTS_VOICE=en-US-AriaNeural

# YouTube Upload (Optional)
YOUTUBE_CLIENT_SECRETS=client_secrets.json
```

### Quality Settings

Edit `generate_supervised.py`:

```python
# Quality threshold (0-100)
MIN_QUALITY_SCORE = 70

# Max retry attempts
MAX_ATTEMPTS = 3

# Categories to generate
CATEGORIES = ['geometry', 'physics', 'probability']
```

---

## 📤 YouTube Upload

### Setup

1. **Create OAuth Credentials:**
   - Go to https://console.cloud.google.com/
   - Create project → Enable "YouTube Data API v3"
   - Create OAuth 2.0 Client ID (Desktop app)
   - Download as `client_secrets.json`

2. **First Upload (authorize):**
```bash
python upload_all_videos.py
# Browser opens → Login → Grant permission
```

3. **Future uploads are automatic!**

### Upload Options

```bash
# Upload all videos in output/videos/
python upload_all_videos.py

# Upload as unlisted
python upload_all_videos.py --privacy unlisted

# Upload as private
python upload_all_videos.py --privacy private

# Specify category
python upload_all_videos.py --category 28  # Science & Technology
```

---

## 🛠️ Troubleshooting

### Common Issues

**"ModuleNotFoundError: No module named 'manim_voiceover'"**
```bash
pip install manim-voiceover edge-tts
```

**"ffmpeg not found"**
```bash
# Windows: Install from https://ffmpeg.org/
# Linux: sudo apt install ffmpeg
# Mac: brew install ffmpeg
```

**"Audio not syncing"**
- Always use `VoiceoverScene`, not `Scene`
- Check that `EdgeTTSService` is set up before voiceover blocks
- Verify audio files are generated in `media/voiceovers/`

**"Quality scores are low"**
- Check problem quality (clear statement, good steps)
- Review AI prompts in `src/ai_agents.py`
- Increase `MAX_ATTEMPTS` for more retries

### Test Commands

```bash
# Test voice generation
python src/voice_generator_free.py

# Test imports
python -c "from src import ai_agents, supervisor_agent"

# Test Manim setup
python -m manim --version

# Validate problems JSON
python -c "import json; json.load(open('data/problems.json'))"
```

---

## 📊 Project Structure

```
manim-generator/
├── Core Scripts
│   ├── generate_supervised.py     # Main AI generator
│   ├── daily_all.py               # Daily automation
│   ├── daily_math.py              # Math-specific
│   ├── daily_physics.py           # Physics-specific
│   ├── render_all.py              # Batch rendering
│   └── upload_all_videos.py       # YouTube uploads
│
├── src/                           # Core modules
│   ├── ai_agents.py              # Claude/Gemini AI
│   ├── supervisor_agent.py       # Quality control
│   ├── edge_tts_service.py       # Free voice service
│   ├── narration_generator.py    # Narration scripts
│   ├── manim_renderer.py         # Video rendering
│   └── youtube_uploader.py       # Upload handler
│
├── data/
│   ├── problems.json             # 143 curated problems
│   └── used_problems.json        # Usage tracking
│
├── output/
│   ├── scripts/                  # Generated .py files
│   ├── videos/                   # Rendered videos
│   └── audio/                    # Voice files
│
├── VIDEO_TEMPLATE.py             # Start here for new videos
└── requirements.txt
```

---

## 📈 Performance Stats

**Production Metrics (May 2026):**
- ✅ 94.4% success rate (17/18 scripts generated)
- ✅ 93.6/100 average quality score
- ✅ ~1 minute per script generation
- ✅ 100% self-healing recovery rate
- ✅ 143 problems in database

**Cost Breakdown:**
- Voice generation: **$0/month** (Edge TTS is free!)
- AI script generation: ~$5-15/month (AWS Bedrock Claude)
- Quality validation: ~$1-5/month (Google Gemini)
- **Total: $6-20/month**

---

## 🔧 Maintenance

### Cleanup

```bash
# Remove temporary files
python cleanup_project.py

# Clear cache
rm -rf media/voiceovers/*
rm -rf __pycache__/
```

### Reset Tracking

```bash
# Reset used problems
echo '{"used_ids": []}' > data/used_problems.json

# Clear output
rm -rf output/scripts/*.py
rm -rf output/videos/*.mp4
```

### Update Dependencies

```bash
pip install --upgrade manim manim-voiceover edge-tts boto3 google-generativeai
```

---

## 🤝 Contributing

This project uses:
- **Manim** - Animation engine by 3Blue1Brown
- **AWS Bedrock** - Claude AI access
- **Google AI** - Gemini API
- **Edge TTS** - Free Microsoft voice synthesis
- **Python 3.11+**

---

## 📝 License

MIT License - See LICENSE file

---

## 🌟 Acknowledgments

- [3Blue1Brown](https://github.com/3b1b/manim) - Manim creator
- [Manim Community](https://www.manim.community/) - Manim development
- Anthropic Claude - Script generation AI
- Google Gemini - Quality validation AI
- Microsoft Edge TTS - Free voice synthesis

---

## 📞 Support

**Common Questions:**

Q: Do I need API keys for voice?
A: No! Edge TTS is completely free, no keys needed.

Q: How much does this cost?
A: $0 for voice, ~$10/month for AI script generation.

Q: Can I use without AWS/Google?
A: Voice works without keys. Script generation needs AI (AWS + Google).

Q: What video format is best?
A: 1080x1920 (vertical) for YouTube Shorts, 1920x1080 for regular YouTube.

Q: How long does generation take?
A: ~1 minute per script, ~5 minutes per video render.

---

**Built with ❤️ for automated educational content creation**

**Last Updated:** May 28, 2026
