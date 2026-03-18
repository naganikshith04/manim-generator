# Manim Shorts Generator 🎬📐

An automated system that generates and uploads 10 YouTube Shorts daily, featuring engaging math problem-solving animations created with Manim.

## 🌟 Features

- **Automated Problem Selection**: Randomly selects diverse math problems from a curated database
- **AI Voice Narration**: Uses ElevenLabs or OpenAI TTS for natural-sounding explanations
- **Beautiful Animations**: Generates Manim animations tailored to each problem type
- **Auto Upload**: Automatically uploads videos to YouTube with proper metadata
- **Cron Job Ready**: Schedule daily batch generation with Windows Task Scheduler or cron
- **Tracking System**: Prevents repeat problems and tracks upload history

## 📁 Project Structure

```
manim-shorts-generator/
├── config/
│   └── settings.py          # Configuration settings
├── data/
│   ├── problems.json        # Problem database (10 starter problems)
│   └── used_problems.json   # Track used problems
├── src/
│   ├── problem_generator.py # Problem selection logic
│   ├── voice_generator.py   # AI voice synthesis
│   ├── script_builder.py    # Manim code generation
│   ├── manim_renderer.py    # Video rendering
│   ├── youtube_uploader.py  # YouTube API integration
│   └── orchestrator.py      # Main workflow coordinator
├── output/
│   ├── scripts/             # Generated Manim scripts
│   ├── audio/               # Voice narration files
│   └── videos/              # Rendered videos
├── logs/                    # Execution logs and results
├── run_daily.py            # Daily batch runner
└── requirements.txt        # Python dependencies
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to the project
cd manim-shorts-generator

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Install Manim (may take a few minutes)
pip install manim

# Install LaTeX for Manim (required for math rendering)
# Windows: Download MiKTeX from https://miktex.org/download
# Linux: sudo apt-get install texlive-full
# Mac: brew install mactex
```

### 2. API Keys Setup

Create a `.env` file in the project root:

```bash
# Copy the example file
copy .env.example .env
```

Edit `.env` and add your API keys:

```env
# Voice Generation (choose one)
ELEVENLABS_API_KEY=your_elevenlabs_key
VOICE_SERVICE=elevenlabs

# Or use OpenAI TTS
OPENAI_API_KEY=your_openai_key
VOICE_SERVICE=openai

# YouTube API (see setup guide below)
YOUTUBE_CLIENT_SECRETS=client_secrets.json
```

### 3. YouTube API Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable **YouTube Data API v3**
4. Create **OAuth 2.0 credentials** (Desktop App)
5. Download the credentials as `client_secrets.json`
6. Place `client_secrets.json` in the project root

On first run, you'll authenticate via browser and credentials will be saved.

### 4. Test the System

```bash
# Test with dry run (no rendering/uploading)
python src/orchestrator.py --dry-run --test

# Generate 1 complete video (for testing)
python src/orchestrator.py --test

# Generate 10 videos (full batch)
python run_daily.py
```

## 📊 Problem Categories

The system includes diverse problem types:

- **Geometry**: Area, perimeter, shapes, coordinate geometry
- **Probability**: Counterintuitive problems, paradoxes
- **Number Theory**: Sequences, patterns, divisibility
- **Algebra**: Equations, factoring, puzzles
- **Logic Puzzles**: Classic riddles, strategic thinking
- **Combinatorics**: Counting, permutations, combinations

## 🎨 Video Style

Each video follows this structure:

1. **Hook (5-10 sec)**: Attention-grabbing question
2. **Problem Setup (10-15 sec)**: Visual presentation of the problem
3. **Solution (20-30 sec)**: Step-by-step animated explanation
4. **Answer (5 sec)**: Final reveal with emphasis

Videos are optimized for YouTube Shorts:
- **Format**: Vertical (1080x1920)
- **Duration**: 30-60 seconds
- **Frame Rate**: 60 FPS
- **Style**: Clean, dark background with vibrant colors

## ⚙️ Configuration

Edit `config/settings.py` to customize:

```python
# Number of daily videos
DAILY_VIDEO_COUNT = 10

# Video quality (-ql, -qm, -qh, -qk)
MANIM_QUALITY = "-qh"

# YouTube privacy
YOUTUBE_PRIVACY_STATUS = "public"  # or "private", "unlisted"

# Scheduling
SCHEDULE_TIME = "06:00"  # Daily run time
```

## 🤖 Automation Setup

### Windows Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger to daily at your preferred time
4. Action: Start a program
   - Program: `C:\path\to\venv\Scripts\python.exe`
   - Arguments: `C:\path\to\manim-shorts-generator\run_daily.py`
   - Start in: `C:\path\to\manim-shorts-generator`

### Linux/Mac Cron

```bash
# Edit crontab
crontab -e

# Add line (runs daily at 6 AM)
0 6 * * * cd /path/to/manim-shorts-generator && /path/to/venv/bin/python run_daily.py >> logs/cron.log 2>&1
```

## 📈 Usage Examples

```bash
# Generate 5 videos
python src/orchestrator.py --count 5

# Dry run (test without rendering)
python src/orchestrator.py --dry-run

# Test mode (1 video)
python src/orchestrator.py --test

# Check problem statistics
python src/problem_generator.py

# Test voice generation
python src/voice_generator.py

# Test script generation
python src/script_builder.py
```

## 📝 Adding More Problems

Edit `data/problems.json` to add problems:

```json
{
  "id": "unique_id",
  "category": "geometry",
  "difficulty": "medium",
  "title": "Problem Title",
  "hook": "Catchy hook question",
  "problem_statement": "Full problem description",
  "visual_description": "How to visualize it",
  "solution_steps": ["Step 1", "Step 2", "Step 3"],
  "answer": "The answer",
  "narration_script": "Full voice-over script",
  "tags": ["tag1", "tag2"]
}
```

## 🔍 Monitoring

- **Logs**: Check `logs/` directory for execution logs
- **Results**: JSON files in `logs/` contain detailed results
- **Videos**: Rendered videos in `output/videos/`
- **Scripts**: Generated Manim code in `output/scripts/`

## 🛠️ Troubleshooting

### Manim Not Found
```bash
pip install manim
# Also install LaTeX (see installation section)
```

### Voice Generation Failed
- Verify API keys in `.env`
- Check API quota/credits
- Try alternative service (ElevenLabs vs OpenAI)

### YouTube Upload Failed
- Check `client_secrets.json` exists
- Re-authenticate: delete `token.pickle` and run again
- Verify YouTube API is enabled in Google Cloud Console

### Rendering Takes Too Long
- Reduce quality: `MANIM_QUALITY = "-qm"` or `"-ql"`
- Reduce video count during testing
- Use more powerful hardware

## 💡 Tips for Success

1. **Start Small**: Test with 1-2 videos before full automation
2. **Check Quality**: Review first few videos manually
3. **Build Problem Library**: Add 50-100 problems for variety
4. **Monitor Uploads**: Check YouTube Studio regularly
5. **Iterate**: Refine narration scripts based on feedback
6. **Backup**: Keep problem database backed up

## 📄 License

This project is open source. Feel free to modify and use for your own channels!

## 🤝 Contributing

To add more problem categories or improve animations:
1. Add problems to `data/problems.json`
2. Enhance animation templates in `src/script_builder.py`
3. Customize narration styles
4. Share your improvements!

## 🎯 Future Enhancements

- [ ] AI-generated problems using GPT-4
- [ ] More animation templates
- [ ] Interactive viewer feedback integration
- [ ] Multi-language support
- [ ] Advanced scheduling (publish at peak times)
- [ ] Analytics dashboard
- [ ] Thumbnail generation

## 📞 Support

For issues or questions:
- Check logs in `logs/` directory
- Review error messages
- Test individual modules
- Consult Manim documentation: https://docs.manim.community/

---

**Happy Math Animating! 🎬📐✨**
