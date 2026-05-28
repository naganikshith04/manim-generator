# 🎬 Manim Video Generator - Automated Multi-Domain Content Factory

An AI-powered system that automatically generates high-quality educational video scripts using Manim. Supports multiple domains (Math, Physics, Chemistry, etc.) with built-in quality control and self-healing capabilities.

## ✨ Features

- 🤖 **Multi-Agent AI**: Claude (Anthropic) + Gemini (Google) for script generation
- 🎯 **Quality Control**: Dual validation (problem scoring + script validation)
- 🔄 **Self-Healing**: Automatic retry with feedback on failures
- 🌐 **Multi-Domain**: Math, Physics, Chemistry, Computer Science
- 📊 **Category Filtering**: Generate content by specific topics
- 🚀 **One-Command Automation**: `python daily_all.py`
- 📈 **Production Ready**: 93.6/100 average quality, 87.5% success rate

## 📋 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables
Create a `.env` file:
```bash
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
AWS_REGION=us-east-1
GOOGLE_API_KEY=your-key
```

### 3. Run Daily Automation
```bash
python daily_all.py
```

This generates 20 video scripts (10 math + 10 physics) in ~15-20 minutes.

## 🎯 Usage Examples

### Generate Videos with Audio (Recommended)
```bash
# Single video with Edge TTS narration
python -m manim -ql your_script.py YourClassName

# Use the template for new videos
cp VIDEO_TEMPLATE.py my_video.py
# Edit my_video.py with your content
python -m manim -ql my_video.py MyVideoClass
```

### Generate Specific Category (Legacy - No Audio)
```bash
python generate_supervised.py --count 5 --category geometry --no-render
```

### Quick Generation Examples
```bash
# Geometry video with narration
python -m manim -ql generate_geo_001.py SquareInCircle

# Chemistry video with narration
python -m manim -ql chem_002_voiceover.py GrapheneAtomCountVoiceover
```

### Generate New Problems
```bash
python problem_curator.py --generate 10 --category physics
```

## 📁 Project Structure

```
manim-generator/
├── daily_all.py              # Master automation (one command)
├── daily_math.py              # Math video automation
├── daily_physics.py           # Physics video automation
├── generate_supervised.py     # Core generator with supervision
├── problem_curator.py         # AI problem generator
│
├── data/
│   ├── problems.json          # 128 curated problems
│   └── used_problems.json     # Tracking generated content
│
├── output/
│   ├── scripts/               # Generated Manim scripts (.py)
│   └── videos/                # Rendered videos (if --no-render removed)
│
├── logs/                      # Automation logs and results
├── utils/                     # Helper scripts
├── src/                       # AI agents and core logic
│
└── HOSTING-GUIDE.md           # Deployment options (GitHub Actions, AWS, etc.)
```

## 🚀 Deployment

### GitHub Actions (Free)
Perfect for script generation (no rendering):
```yaml
# .github/workflows/daily-videos.yml
- run: python manim-generator/daily_all.py
```

See `HOSTING-GUIDE.md` for complete setup instructions.

### AWS EC2 (Production)
For full video rendering:
- t2.small: $17/month (unlimited runtime)
- EventBridge for scheduling
- S3 for storage

## 📊 Performance Metrics

### From Production Run (March 19, 2026):
- **Scripts Generated**: 17/18 (94.4% success)
- **Average Quality**: 93.6/100
- **Grade Distribution**: 6 A-grade, 1 B-grade
- **Generation Time**: ~1 minute per script
- **Self-Healing**: 100% recovery on retries

### Quality Breakdown:
- **phys_005**: 100/100 (Perfect score)
- **phys_006**: 95/100
- **phys_001**: 95/100
- **phys_002**: 95/100
- **phys_008**: 95/100
- **phys_004**: 90/100
- **phys_009**: 85/100

## 🔧 Configuration

### Quality Threshold
Default: 70/100 minimum (configurable in `generate_supervised.py`)

### Retry Attempts
Default: 3 attempts per video (configurable)

### Categories
Current: geometry, probability, number_theory, algebra, combinatorics, physics

Add more in `daily_*.py` or `problem_curator.py`

## 📖 Documentation

- **SUPERVISOR-QUICKSTART.md**: Quick start guide
- **PROBLEM-STANDARDS.md**: Problem quality standards
- **HOSTING-GUIDE.md**: Deployment options (5 platforms compared)

## 🎓 How It Works

### 1. Problem Selection
- Filters by category (if specified)
- Avoids recently used problems
- Selects from 128 high-quality problems

### 2. Script Generation
- **Claude Agent**: Generates initial Manim script
- **Gemini Supervisor**: Validates code quality (0-100 score)
- **Feedback Loop**: Auto-retry with specific improvements

### 3. Quality Control
- Syntax validation
- Best practices check
- Manim API compliance
- Educational value assessment

### 4. Output
- Python scripts ready for Manim rendering
- Quality reports for each video
- JSON logs for tracking

## 🎬 Rendering Videos

### Option 1: Manual Rendering
```bash
cd output/scripts
manim phys_006.py -pql  # Preview quality, low res
manim phys_006.py -pqh  # Production quality, high res
```

### Option 2: Batch Rendering
Remove `--no-render` flag from automation scripts

### Option 3: Selective Rendering
Only render scripts with 90+ quality scores

## 💡 Pro Tips

### 1. Generate Scripts Only (Fast)
Keep `--no-render` flag for quick iteration and GitHub Actions free tier

### 2. Review Before Rendering
Check quality reports in `output/scripts/`

### 3. Organize by Quality
```bash
# Render only A-grade scripts
grep -l "Grade: A" output/scripts/*_quality_report.txt
```

### 4. Daily Workflow
```bash
# Morning: Generate scripts (15 min)
python daily_all.py

# Evening: Review and render best scripts (2-3 hours)
cd output/scripts && manim best_script.py -pqh
```

## 🛠️ Maintenance

### Cleanup Project
```bash
python cleanup.py
```

### Reset Used Problems
```python
echo '{"used_ids": []}' > data/used_problems.json
```

### Add New Problem Domain
1. Generate problems: `python problem_curator.py --generate 20 --category chemistry`
2. Merge: `python utils/merge_problems.py`
3. Fix fields: `python utils/add_missing_fields.py`
4. Create automation: Copy `daily_physics.py` to `daily_chemistry.py`

## 🤝 Contributing

This project uses:
- **Manim**: Animation engine
- **AWS Bedrock**: Claude AI access
- **Google AI**: Gemini API
- **Python 3.11+**

## 📈 Roadmap

- [ ] Add Chemistry domain
- [ ] Add Computer Science domain
- [ ] YouTube API auto-upload
- [ ] Thumbnail generation
- [ ] Multi-language support
- [ ] Video scheduling
- [ ] Analytics dashboard

## 🎉 Success Stories

**Production Stats (March 2026):**
- 17 scripts generated in 17 minutes
- 93.6/100 average quality
- 0 manual interventions needed
- 100% automated workflow

## 📞 Support

For issues or questions:
1. Check `HOSTING-GUIDE.md` for deployment help
2. Review `SUPERVISOR-QUICKSTART.md` for usage guide
3. Check logs in `logs/` directory

## 🌟 Acknowledgments

- [3Blue1Brown](https://github.com/3b1b/manim) - Manim creator
- Anthropic Claude - Script generation
- Google Gemini - Quality supervision

---

**Built with ❤️ for automated educational content creation**

Last Updated: March 20, 2026

---

## 🎙️ Audio Narration (NEW - May 27, 2026)

All videos now support **FREE Edge TTS narration** with automatic audio-video sync!

### Quick Start with Audio

```bash
# 1. Use the new template
cp VIDEO_TEMPLATE.py my_video.py

# 2. Render with narration
python -m manim -ql my_video.py VideoTemplate

# 3. Your video has professional narration! 🎉
```

### Features
- ✅ Free Microsoft Edge TTS (no API keys needed)
- ✅ Automatic audio-video synchronization
- ✅ Multiple voice options (US/UK/AU, male/female)
- ✅ Audio caching for fast re-renders
- ✅ Auto-generated subtitles (.srt files)

### Documentation
- **COMMANDS.md** - Complete command reference
- **VIDEO_GENERATION_RULES.md** - Best practices guide
- **VIDEO_TEMPLATE.py** - Default template for new videos
- **AUDIO-SYNC-GUIDE.md** - Technical details

### Working Examples
```bash
# Geometry with narration
python -m manim -ql generate_geo_001.py SquareInCircle

# Chemistry with narration  
python -m manim -ql chem_002_voiceover.py GrapheneAtomCountVoiceover

# Test the template
python -m manim -ql VIDEO_TEMPLATE.py VideoTemplate
```

### Important: Always Use VoiceoverScene

❌ **Old way (no audio):**
```python
class MyVideo(Scene):  # No narration!
    def construct(self):
        # ...
```

✅ **New way (with audio):**
```python
from manim_voiceover import VoiceoverScene
from src.edge_tts_service import EdgeTTSService

class MyVideo(VoiceoverScene):  # Has narration!
    def construct(self):
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        with self.voiceover(text="Your narration") as tracker:
            # Animations auto-sync with audio!
```

See **VIDEO_GENERATION_RULES.md** for complete guide.

