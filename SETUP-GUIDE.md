# Complete Setup Guide 🔧

Step-by-step instructions to get your Manim Shorts Generator running.

## Prerequisites

- Python 3.10 or higher
- Windows 10/11, Linux, or macOS
- At least 4GB RAM
- 10GB free disk space
- Internet connection

## Step 1: Install Python Dependencies

```bash
# Navigate to project directory
cd manim-shorts-generator

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Upgrade pip
python -m pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt
```

## Step 2: Install Manim

Manim requires additional system dependencies:

### Windows

1. **Install LaTeX (MiKTeX)**:
   - Download from: https://miktex.org/download
   - Run installer (select "Install for all users")
   - During installation, choose "Always install missing packages on-the-fly"

2. **Install FFmpeg**:
   - Download from: https://ffmpeg.org/download.html
   - Extract to `C:\ffmpeg`
   - Add to PATH: `C:\ffmpeg\bin`

3. **Install Manim**:
   ```bash
   pip install manim
   ```

### Linux (Ubuntu/Debian)

```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install -y \
    build-essential \
    python3-dev \
    libcairo2-dev \
    libpango1.0-dev \
    ffmpeg \
    texlive-full

# Install Manim
pip install manim
```

### macOS

```bash
# Install Homebrew if not installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install cairo pango ffmpeg
brew install --cask mactex

# Install Manim
pip install manim
```

## Step 3: Get API Keys

### Option A: ElevenLabs (Recommended)

1. Go to https://elevenlabs.io/
2. Sign up for an account
3. Navigate to Profile → API Keys
4. Create new API key
5. Copy the key

**Cost**: ~$5/month for Starter plan (30,000 characters)
- Enough for 300+ shorts per month

### Option B: OpenAI TTS

1. Go to https://platform.openai.com/
2. Create account and add payment method
3. Navigate to API Keys
4. Create new secret key
5. Copy the key

**Cost**: $0.015 per 1,000 characters
- ~$0.50 per 100 videos

## Step 4: Set Up YouTube API

### Create Google Cloud Project

1. **Go to Google Cloud Console**:
   - Visit: https://console.cloud.google.com/

2. **Create New Project**:
   - Click "Select a project" → "New Project"
   - Name: "Math Shorts Generator"
   - Click "Create"

3. **Enable YouTube Data API v3**:
   - Navigate to "APIs & Services" → "Library"
   - Search for "YouTube Data API v3"
   - Click on it and click "Enable"

4. **Create OAuth 2.0 Credentials**:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - Configure consent screen if prompted:
     - User Type: External
     - App name: Math Shorts Generator
     - User support email: your email
     - Developer contact: your email
   - Application type: "Desktop app"
   - Name: "Math Shorts Desktop"
   - Click "Create"

5. **Download Credentials**:
   - Click the download icon next to your OAuth 2.0 Client ID
   - Save as `client_secrets.json`
   - Move to project root directory

### First-Time Authentication

When you first run the uploader:
```bash
python src/youtube_uploader.py
```

- A browser window will open
- Sign in to your YouTube account
- Allow the app to access your YouTube channel
- Credentials will be saved to `token.pickle`

## Step 5: Configure Environment Variables

Create `.env` file:

```bash
# Copy example file
copy .env.example .env  # Windows
# cp .env.example .env  # Linux/Mac
```

Edit `.env`:

```env
# Voice Service (choose one)
VOICE_SERVICE=elevenlabs
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
ELEVENLABS_VOICE_ID=EXAVITQu4vr4xnSDxMaL

# Alternative: OpenAI TTS
# VOICE_SERVICE=openai
# OPENAI_API_KEY=your_openai_api_key_here
# OPENAI_VOICE=alloy

# YouTube API
YOUTUBE_CLIENT_SECRETS=client_secrets.json
```

## Step 6: Verify Installation

Test each component:

```bash
# Test problem selection
python src/problem_generator.py

# Test voice generation (requires API key)
python src/voice_generator.py

# Test script generation
python src/script_builder.py

# Test YouTube authentication
python src/youtube_uploader.py

# Test full pipeline (dry run)
python src/orchestrator.py --dry-run --test
```

## Step 7: Generate First Video

```bash
# Generate 1 test video
python src/orchestrator.py --test

# This will:
# 1. Select 1 random problem
# 2. Generate voice narration
# 3. Create Manim script
# 4. Render video (may take 5-10 minutes)
# 5. Upload to YouTube
```

Expected output:
```
[1/5] Selecting problems...
[2/5] Generating voice narration...
[3/5] Generating Manim scripts...
[4/5] Rendering videos with Manim...
[5/5] Uploading to YouTube...
✓ Upload successful!
```

## Step 8: Set Up Automation

### Windows Task Scheduler

1. **Create Batch File** (`run_task.bat`):
   ```batch
   @echo off
   cd /d C:\path\to\manim-shorts-generator
   call venv\Scripts\activate
   python run_daily.py
   pause
   ```

2. **Open Task Scheduler**:
   - Press Win+R, type `taskschd.msc`, press Enter

3. **Create Basic Task**:
   - Click "Create Basic Task"
   - Name: "Manim Shorts Generator"
   - Trigger: Daily
   - Time: 06:00 AM (or your preferred time)
   - Action: Start a program
   - Program: `C:\path\to\manim-shorts-generator\run_task.bat`
   - Finish

### Linux/Mac Cron

```bash
# Edit crontab
crontab -e

# Add this line (runs daily at 6 AM)
0 6 * * * cd /path/to/manim-shorts-generator && source venv/bin/activate && python run_daily.py >> logs/cron.log 2>&1
```

## Troubleshooting

### LaTeX Not Found

**Error**: "LaTeX not found"

**Solution**:
- Ensure MiKTeX/TeX Live is installed
- Add to PATH environment variable
- Restart terminal/command prompt

### FFmpeg Not Found

**Error**: "ffmpeg: command not found"

**Solution**:
- Install FFmpeg
- Add to PATH
- Restart terminal

### Manim Rendering Slow

**Issue**: Videos take 10+ minutes to render

**Solutions**:
1. Lower quality: Edit `config/settings.py`:
   ```python
   MANIM_QUALITY = "-qm"  # or "-ql" for fastest
   ```

2. Use faster hardware
3. Reduce frame rate:
   ```python
   FRAME_RATE = 30  # instead of 60
   ```

### YouTube API Quota Exceeded

**Error**: "quotaExceeded"

**Solutions**:
- Default quota: 10,000 units/day
- 1 upload = ~1,600 units
- Can upload ~6 videos/day
- Request quota increase from Google

### Voice API Errors

**Error**: "Invalid API key"

**Solutions**:
- Verify API key in `.env`
- Check for extra spaces
- Ensure account has credits
- Try generating directly on website

## Cost Estimation

### Monthly Running Costs

**Voice Generation** (10 videos/day):
- ElevenLabs Starter: $5/month (includes 30K chars)
- OpenAI TTS: ~$15/month (0.015 per 1K chars)

**Video Rendering**:
- Free (local compute)
- Time: ~1-2 hours per 10 videos

**YouTube API**:
- Free (within quota)
- May need quota increase for 10 videos/day

**Total**: ~$5-20/month depending on voice service

## Next Steps

1. ✅ Complete setup
2. ✅ Test with 1 video
3. ✅ Review video quality
4. ✅ Adjust narration scripts if needed
5. ✅ Add more problems to database
6. ✅ Set up automation
7. ✅ Monitor first few days
8. ✅ Scale up to full automation

## Support Resources

- **Manim Docs**: https://docs.manim.community/
- **ElevenLabs**: https://docs.elevenlabs.io/
- **YouTube API**: https://developers.google.com/youtube/v3
- **FFmpeg**: https://ffmpeg.org/documentation.html

## Quick Reference

```bash
# Test components
python src/problem_generator.py
python src/voice_generator.py
python src/youtube_uploader.py

# Generate videos
python src/orchestrator.py --test          # 1 video
python src/orchestrator.py --count 5       # 5 videos
python run_daily.py                        # 10 videos

# Dry run (no rendering)
python src/orchestrator.py --dry-run

# Check logs
cat logs/manim_shorts.log
cat logs/results_*.json
```

---

**You're all set! 🎉 Start generating amazing math shorts!**
