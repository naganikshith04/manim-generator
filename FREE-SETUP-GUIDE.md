# 🆓 Free Setup Guide - Run on Your Laptop

## Overview

This guide shows you how to run the Manim Video Generator completely FREE on your laptop, with automatic YouTube uploads using only free services.

**Total Cost: $0/month** ✅

---

## 🎙️ Free Voice Options

You have 3 completely free options for voice generation:

### Option 1: Edge TTS (Recommended - Best Quality)
**Microsoft's free text-to-speech service**

✅ **Pros:**
- Excellent voice quality (natural-sounding)
- Multiple voices and languages
- Completely free, no API key needed
- Fast generation

❌ **Cons:**
- Requires internet connection

**Setup:**
```bash
pip install edge-tts
```

**Voices Available:**
- `en-US-AriaNeural` (Female, clear)
- `en-US-GuyNeural` (Male, professional)
- `en-GB-SoniaNeural` (British Female)
- `en-GB-RyanNeural` (British Male)

### Option 2: gTTS (Google Text-to-Speech)
**Google's free TTS service**

✅ **Pros:**
- Completely free
- No API key needed
- Simple to use

❌ **Cons:**
- Basic quality (robotic)
- Limited voice options

**Setup:**
```bash
pip install gtts
```

### Option 3: pyttsx3 (Offline TTS)
**Offline text-to-speech engine**

✅ **Pros:**
- Works offline
- No internet needed
- Free forever

❌ **Cons:**
- Lower quality
- System-dependent voices

**Setup:**
```bash
pip install pyttsx3
```

---

## 📺 YouTube Upload Setup (FREE)

YouTube Data API v3 is **completely free** within generous quota limits.

### Free Quota:
- **10,000 units/day** (enough for ~6 uploads/day)
- 1 video upload = ~1,600 units
- 100% free forever

### Setup Steps:

#### 1. Create Google Cloud Project
1. Go to https://console.cloud.google.com/
2. Click "Create Project"
3. Name: "Manim Video Generator"
4. Click "Create"

#### 2. Enable YouTube Data API v3
1. In your project, go to "APIs & Services" → "Library"
2. Search for "YouTube Data API v3"
3. Click on it and click "Enable"

#### 3. Create OAuth 2.0 Credentials
1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. If prompted, configure consent screen:
   - User Type: **External**
   - App name: "Manim Video Generator"
   - User support email: (your email)
   - Developer contact: (your email)
   - Click "Save and Continue"
   - Scopes: Skip (click "Save and Continue")
   - Test users: Add your email
   - Click "Save and Continue"
4. Back to Create OAuth client ID:
   - Application type: **Desktop app**
   - Name: "Manim Desktop"
   - Click "Create"
5. Download the credentials file
6. Rename to `client_secrets.json`
7. Place in project root directory

#### 4. First-Time Authentication
When you first run the uploader, it will:
1. Open browser window
2. Ask you to sign in to your YouTube account
3. Request permission to upload videos
4. Save credentials to `token.pickle` (for future use)

---

## 🖥️ Laptop Server Setup

### System Requirements
- **OS:** Windows 10/11
- **RAM:** 8GB minimum (16GB recommended)
- **Storage:** 50GB free space
- **Internet:** Stable connection for uploads

### Installation Steps

#### 1. Install Python Dependencies
```bash
cd manim-generator
pip install -r requirements.txt

# Install free voice service
pip install edge-tts
```

#### 2. Install Manim
See `SETUP-GUIDE.md` for detailed Manim installation

Quick version:
```bash
pip install manim
```

#### 3. Configure Free Services
Create `.env` file:
```bash
# Copy from example
copy .env.example .env
```

Edit `.env`:
```bash
# Voice Generation - FREE Edge TTS
VOICE_SERVICE=edge-tts
EDGE_TTS_VOICE=en-US-AriaNeural

# AI Generation (Required for script generation)
AWS_ACCESS_KEY_ID=your-aws-key
AWS_SECRET_ACCESS_KEY=your-aws-secret
AWS_REGION=us-east-1
GOOGLE_API_KEY=your-google-key

# YouTube Upload
YOUTUBE_CLIENT_SECRETS=client_secrets.json
```

**Note:** AWS and Google AI are needed for script generation (they have free tiers or are cheap ~$5-20/month)

---

## ⚡ Quick Start - Generate & Upload

### Test System (No Upload)
```bash
# Generate 1 script only (fast test)
python generate_supervised.py --count 1 --category geometry --no-render

# Check output/scripts/ folder for generated script
```

### Generate & Render Video
```bash
# Generate + render 1 video (takes 5-10 minutes)
python generate_supervised.py --count 1 --category math
```

### Upload to YouTube
```bash
# Run the YouTube uploader test
python src/youtube_uploader.py

# This will:
# 1. Open browser for authentication
# 2. Save credentials
# 3. You're ready to upload!
```

---

## 🚀 Daily Automation on Your Laptop

### Option 1: Windows Task Scheduler

#### Step 1: Create Batch Script
Create `auto_generate_and_upload.bat`:
```batch
@echo off
echo ========================================
echo Manim Video Generator - Daily Run
echo ========================================

cd /d "c:\Users\nagan\OneDrive - Nanyang Technological University\Desktop\projects\manim-shorts-generator\manim-generator"
call venv\Scripts\activate

echo.
echo [1/3] Generating scripts...
python generate_supervised.py --count 5 --no-render

echo.
echo [2/3] Rendering videos...
python render_all.py

echo.
echo [3/3] Uploading to YouTube...
python upload_all_videos.py

echo.
echo ========================================
echo Daily run complete!
echo ========================================
pause
```

#### Step 2: Schedule Task
1. Press `Win + R`, type `taskschd.msc`, press Enter
2. Click "Create Basic Task"
3. Name: "Manim Daily Generator"
4. Trigger: **Daily**
5. Time: Choose when laptop will be on (e.g., 2:00 AM)
6. Action: **Start a program**
7. Program: `C:\path\to\auto_generate_and_upload.bat`
8. Finish

**Important:** Keep laptop plugged in and awake during scheduled time

### Option 2: Manual Daily Run
```bash
# Run this command once per day
python daily_all.py
```

This will:
1. Generate 20 scripts (10 math + 10 physics)
2. Render videos
3. Upload to YouTube

**Time:** ~2-3 hours total

---

## 🎬 Workflow Example

### Morning Routine (5 minutes)
```bash
# Generate 10 scripts for the day
python generate_supervised.py --count 10 --no-render
```

### Afternoon (Let it run 2-3 hours)
```bash
# Render all generated scripts
python render_all.py
```

### Evening (30 minutes)
```bash
# Upload videos to YouTube
python upload_all_videos.py
```

---

## 💡 Pro Tips for Laptop Server

### 1. Power Management
```
Settings → System → Power & Sleep
- Screen: Never
- Sleep: Never
- When plugged in: Never sleep
```

### 2. Prevent Interruptions
- Disable Windows updates during work hours
- Close unnecessary programs
- Use Task Manager to monitor resource usage

### 3. Monitor Progress
```bash
# Check logs in real-time
type logs\supervised_*.json

# View latest run results
python -c "import json; print(json.load(open('logs/supervised_latest.json', 'r')))"
```

### 4. Optimize for Speed
```bash
# Use low quality for testing
python generate_supervised.py --count 5 -ql

# Use medium quality for faster production
python generate_supervised.py --count 5 -qm

# Use high quality for final uploads
python generate_supervised.py --count 5 -qh
```

---

## 📊 Expected Performance

### On Typical Laptop (16GB RAM):
- Script generation: **~1 minute per video**
- Video rendering (medium quality): **~5-10 minutes per video**
- YouTube upload: **~2-5 minutes per video**

### Daily Production:
- **10 videos/day**: ~2 hours total
- **5 videos/day**: ~1 hour total
- **20 videos/day**: ~4 hours total

---

## 🆓 Cost Breakdown

### Completely Free:
- ✅ Voice Generation (Edge TTS)
- ✅ YouTube Uploads (6-8 videos/day free)
- ✅ Video Rendering (local compute)
- ✅ Manim Software

### Required (Cheap):
- AWS Bedrock (Claude): **~$5-15/month** for script generation
- Google AI (Gemini): **~$0-5/month** for quality control

**Total: $5-20/month** for AI services only

---

## 🎯 Getting Started Checklist

### Today:
- [ ] Install dependencies: `pip install edge-tts`
- [ ] Set up YouTube OAuth (20 minutes)
- [ ] Get AWS + Google API keys
- [ ] Test voice generation
- [ ] Test YouTube authentication

### Tomorrow:
- [ ] Generate 1 test video
- [ ] Upload to YouTube (unlisted/private)
- [ ] Review quality
- [ ] Adjust settings if needed

### This Week:
- [ ] Generate 5-10 videos
- [ ] Upload to YouTube
- [ ] Monitor performance
- [ ] Set up daily automation

---

## 🔧 Troubleshooting

### Voice Generation Issues
```bash
# Test Edge TTS
edge-tts --text "This is a test" --write-media test.mp3

# List available voices
edge-tts --list-voices
```

### YouTube Upload Issues
```bash
# Re-authenticate
del token.pickle
python src/youtube_uploader.py
```

### Rendering Too Slow
```bash
# Use lower quality
python generate_supervised.py --count 5 -qm

# Or skip rendering, upload raw scripts
python generate_supervised.py --count 5 --no-render
```

---

## 📞 Support

If you encounter issues:
1. Check logs in `logs/` directory
2. Review error messages
3. Test each component individually
4. Verify API keys in `.env`

---

## 🚀 Next Steps

Once you have the free setup working:

1. **Scale Up:** Generate 10-20 videos/day
2. **Optimize:** Fine-tune voice and rendering quality
3. **Monitor:** Track YouTube analytics
4. **Upgrade:** Consider paid voice service (ElevenLabs) for better quality later

---

**You're all set to run your Manim video generator for FREE on your laptop!** 🎉

Start with YouTube OAuth setup and Edge TTS voice, then generate your first video.
