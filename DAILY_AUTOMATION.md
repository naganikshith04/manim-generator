# Daily Automation Pipeline

**Goal:** Fully automated problem → video → upload pipeline

---

## Pipeline Overview

```
┌──────────────────┐
│  1. Research     │  Find viral problems
│     Problems     │  (Manual or AI-assisted)
└────────┬─────────┘
         ↓
┌──────────────────┐
│  2. Generate     │  Create problem JSON
│     Problems     │  (AI with Claude/GPT)
└────────┬─────────┘
         ↓
┌──────────────────┐
│  3. Create       │  Manim + Edge TTS
│     Videos       │  (Automated)
└────────┬─────────┘
         ↓
┌──────────────────┐
│  4. Upload       │  YouTube Shorts
│                  │  TikTok
│                  │  (Automated)
└──────────────────┘
```

**Time:** ~30-60 minutes per batch (mostly automated)
**Frequency:** Daily, weekly, or on-demand

---

## Step 1: Problem Research/Generation

### Option A: Manual Research (30 min/week)

Use **VIRAL_PROBLEM_GUIDE.md** to find problems:
1. Check Twitter/Reddit trends
2. Browse viral YouTube Shorts
3. Look at competition math problems
4. Track in spreadsheet

### Option B: AI-Assisted Generation (10 min/day)

**Script:** `research_problems_ai.py`

```python
#!/usr/bin/env python3
"""
AI-assisted problem discovery
Uses Claude to find viral problem ideas
"""
import anthropic
import json

def research_viral_problems(topic, count=5):
    """
    Ask AI for viral problem ideas
    
    Args:
        topic: Category (geometry, probability, etc.)
        count: Number of problems to generate
    """
    
    client = anthropic.Anthropic()
    
    prompt = f"""Generate {count} viral-worthy {topic} problems that would get high engagement on YouTube Shorts/TikTok.

For each problem, provide:
1. A catchy title
2. An engaging hook question
3. The problem statement
4. 3-5 solution steps
5. The surprising answer
6. Why it's viral-worthy

Focus on:
- Counterintuitive results
- Visual appeal
- Relatable scenarios
- "Wait, really?!" moments

Format as JSON array."""
    
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}]
    )
    
    # Parse and save
    problems = json.loads(response.content[0].text)
    
    # Add to database
    with open('data/problems.json', 'r+') as f:
        existing = json.load(f)
        existing.extend(problems)
        f.seek(0)
        json.dump(existing, f, indent=2)
    
    print(f"✅ Added {count} {topic} problems")
    return problems

if __name__ == "__main__":
    # Daily research
    research_viral_problems("geometry", count=3)
    research_viral_problems("probability", count=2)
```

**Usage:**
```bash
python research_problems_ai.py
```

---

## Step 2: Daily Video Generation

### Automated Generation Script

**Script:** `daily_generate.py`

```python
#!/usr/bin/env python3
"""
Daily automated video generation
Generates N videos from problem database
"""
import json
import random
import subprocess
from datetime import datetime
from pathlib import Path

def daily_batch_generation(videos_per_day=5):
    """
    Generate daily batch of videos
    
    Strategy:
    - Mix of categories (variety)
    - Prioritize new/ungenerated problems
    - Track what's been generated
    """
    
    # Load problems
    with open('data/problems.json') as f:
        problems = json.load(f)
    
    # Load generation history
    history_file = Path('data/generation_history.json')
    if history_file.exists():
        with open(history_file) as f:
            history = json.load(f)
    else:
        history = {'generated': [], 'last_run': None}
    
    # Filter ungenerated problems
    generated_ids = set(history['generated'])
    available = [p for p in problems if p['id'] not in generated_ids]
    
    if not available:
        print("⚠️  All problems generated! Resetting history...")
        available = problems
        history['generated'] = []
    
    # Select diverse batch
    categories = {}
    for p in available:
        cat = p.get('category', 'other')
        categories.setdefault(cat, []).append(p)
    
    # Pick 1-2 from each category up to target count
    batch = []
    for cat, probs in categories.items():
        batch.extend(random.sample(probs, min(2, len(probs))))
        if len(batch) >= videos_per_day:
            break
    
    batch = batch[:videos_per_day]
    
    # Generate videos
    print(f"🎬 Generating {len(batch)} videos...")
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d')}\n")
    
    generated_files = []
    
    for i, problem in enumerate(batch, 1):
        pid = problem['id']
        print(f"[{i}/{len(batch)}] {pid} - {problem['title']}")
        
        # Generate using category script
        result = subprocess.run(
            f"python generate_by_category.py --category {problem['category']} --count 1",
            shell=True,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            # Find generated file
            video_path = Path(f"media/videos/generated_{pid}/1920p15/Video_{pid.replace('-', '_')}.mp4")
            if video_path.exists():
                generated_files.append({
                    'id': pid,
                    'path': str(video_path),
                    'title': problem['title'],
                    'category': problem['category']
                })
                print(f"  ✅ SUCCESS\n")
            else:
                print(f"  ⚠️  Video not found\n")
        else:
            print(f"  ❌ FAILED\n")
    
    # Update history
    history['generated'].extend([p['id'] for p in batch])
    history['last_run'] = datetime.now().isoformat()
    history['runs'] = history.get('runs', [])
    history['runs'].append({
        'date': datetime.now().isoformat(),
        'count': len(generated_files),
        'videos': generated_files
    })
    
    with open(history_file, 'w') as f:
        json.dump(history, f, indent=2)
    
    # Create daily summary
    summary_file = Path(f"output/daily_summary_{datetime.now().strftime('%Y%m%d')}.json")
    summary_file.parent.mkdir(exist_ok=True)
    with open(summary_file, 'w') as f:
        json.dump({
            'date': datetime.now().isoformat(),
            'videos': generated_files,
            'total': len(generated_files)
        }, f, indent=2)
    
    print(f"\n{'='*70}")
    print(f"✅ Generated {len(generated_files)}/{len(batch)} videos")
    print(f"📄 Summary: {summary_file}")
    print(f"{'='*70}")
    
    return generated_files

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--count', type=int, default=5,
                       help='Videos per day (default: 5)')
    args = parser.parse_args()
    
    daily_batch_generation(args.count)
```

**Usage:**
```bash
# Generate 5 videos daily
python daily_generate.py --count 5

# Generate 10 videos
python daily_generate.py --count 10
```

---

## Step 3: Upload Automation

### YouTube Shorts Upload

**Script:** `upload_youtube.py`

```python
#!/usr/bin/env python3
"""
Upload videos to YouTube Shorts
"""
import json
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def upload_to_youtube(video_path, title, description, tags):
    """
    Upload video to YouTube Shorts
    
    Args:
        video_path: Path to MP4 file
        title: Video title (< 100 chars)
        description: Video description
        tags: List of tags
    """
    
    # Load credentials
    creds = Credentials.from_authorized_user_file('youtube_token.json')
    youtube = build('youtube', 'v3', credentials=creds)
    
    # Prepare request
    request_body = {
        'snippet': {
            'title': title,
            'description': description + "\n\n#Shorts #Math #Education",
            'tags': tags,
            'categoryId': '27'  # Education
        },
        'status': {
            'privacyStatus': 'public',
            'selfDeclaredMadeForKids': False
        }
    }
    
    # Upload
    media = MediaFileUpload(video_path, mimetype='video/mp4', resumable=True)
    request = youtube.videos().insert(
        part='snippet,status',
        body=request_body,
        media_body=media
    )
    
    response = request.execute()
    
    video_id = response['id']
    print(f"✅ Uploaded: https://youtube.com/shorts/{video_id}")
    
    return video_id

def batch_upload_youtube(summary_file):
    """
    Upload all videos from daily summary
    """
    with open(summary_file) as f:
        summary = json.load(f)
    
    uploaded = []
    
    for video in summary['videos']:
        title = f"{video['title']} #Shorts"
        description = f"Can you solve this {video['category']} problem? 🤔"
        tags = [video['category'], 'math', 'puzzle', 'shorts']
        
        try:
            video_id = upload_to_youtube(video['path'], title, description, tags)
            uploaded.append({'id': video['id'], 'youtube_id': video_id})
        except Exception as e:
            print(f"❌ Failed to upload {video['id']}: {e}")
    
    return uploaded

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        batch_upload_youtube(sys.argv[1])
    else:
        print("Usage: python upload_youtube.py output/daily_summary_YYYYMMDD.json")
```

### TikTok Upload

**Script:** `upload_tiktok.py`

```python
#!/usr/bin/env python3
"""
Upload videos to TikTok
"""
# Similar structure to YouTube upload
# Uses TikTok API or Playwright for automation
```

---

## Step 4: Scheduling Automation

### Cron Job (Linux/Mac)

```bash
# Edit crontab
crontab -e

# Add daily automation (runs at 9 AM)
0 9 * * * cd /path/to/manim-generator && /usr/bin/python3 daily_pipeline.py >> logs/daily.log 2>&1
```

### Windows Task Scheduler

```powershell
# Create scheduled task
$action = New-ScheduledTaskAction -Execute "python" -Argument "daily_pipeline.py" -WorkingDirectory "C:\path\to\manim-generator"
$trigger = New-ScheduledTaskTrigger -Daily -At 9am
Register-ScheduledTask -Action $action -Trigger $trigger -TaskName "ManimDailyGeneration"
```

### Complete Pipeline Script

**Script:** `daily_pipeline.py`

```python
#!/usr/bin/env python3
"""
Complete daily automation pipeline
"""
import subprocess
from pathlib import Path
from datetime import datetime

def run_daily_pipeline(videos_per_day=5, upload=True):
    """
    Full automation:
    1. Optional: Research new problems (weekly)
    2. Generate videos
    3. Upload to platforms
    4. Log results
    """
    
    log_file = Path(f"logs/pipeline_{datetime.now().strftime('%Y%m%d')}.log")
    log_file.parent.mkdir(exist_ok=True)
    
    print("="*70)
    print(f"🚀 DAILY PIPELINE - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    
    # Step 1: Optional AI research (run on Sundays)
    if datetime.now().weekday() == 6:  # Sunday
        print("\n📚 Step 1: AI Problem Research")
        subprocess.run("python research_problems_ai.py", shell=True)
    
    # Step 2: Generate videos
    print(f"\n🎬 Step 2: Generate {videos_per_day} Videos")
    result = subprocess.run(
        f"python daily_generate.py --count {videos_per_day}",
        shell=True,
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print("❌ Video generation failed!")
        return False
    
    # Find today's summary
    summary_file = Path(f"output/daily_summary_{datetime.now().strftime('%Y%m%d')}.json")
    
    if not summary_file.exists():
        print("❌ No videos generated!")
        return False
    
    # Step 3: Upload (if enabled)
    if upload:
        print("\n📤 Step 3: Upload to Platforms")
        
        # YouTube Shorts
        print("  → YouTube Shorts...")
        subprocess.run(f"python upload_youtube.py {summary_file}", shell=True)
        
        # TikTok
        print("  → TikTok...")
        subprocess.run(f"python upload_tiktok.py {summary_file}", shell=True)
    else:
        print("\n⏭️  Step 3: Skipped (upload disabled)")
    
    print("\n✅ Pipeline complete!")
    print("="*70)
    
    return True

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--count', type=int, default=5)
    parser.add_argument('--no-upload', action='store_true',
                       help='Skip upload step (generate only)')
    args = parser.parse_args()
    
    run_daily_pipeline(args.count, upload=not args.no_upload)
```

---

## Quick Start

### One-Time Setup

```bash
# 1. Install additional dependencies
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib

# 2. Set up YouTube API credentials
# - Go to Google Cloud Console
# - Enable YouTube Data API v3
# - Create OAuth 2.0 credentials
# - Download as youtube_credentials.json

# 3. Authenticate
python setup_youtube_auth.py

# 4. Test generation
python daily_generate.py --count 1

# 5. Test upload (dry run)
python daily_pipeline.py --count 1
```

### Daily Usage

```bash
# Manual run
python daily_pipeline.py --count 5

# Generate only (no upload)
python daily_pipeline.py --count 5 --no-upload

# Or let cron/scheduler handle it automatically
```

---

## Configuration

**File:** `automation_config.json`

```json
{
  "daily": {
    "videos_per_day": 5,
    "schedule": "09:00",
    "categories": ["geometry", "probability", "algebra", "physics"],
    "auto_upload": true
  },
  "youtube": {
    "channel_id": "YOUR_CHANNEL_ID",
    "default_privacy": "public",
    "default_category": "27",
    "tags": ["math", "shorts", "education", "puzzle"]
  },
  "tiktok": {
    "username": "YOUR_USERNAME",
    "auto_post": true
  },
  "research": {
    "ai_research": true,
    "frequency": "weekly",
    "problems_per_week": 10
  }
}
```

---

## Monitoring & Logging

### Dashboard (Optional)

Create simple HTML dashboard:
```bash
python create_dashboard.py
# Opens localhost:8000 with stats
```

### Logs

```bash
# View today's log
tail -f logs/pipeline_$(date +%Y%m%d).log

# View generation history
cat data/generation_history.json | jq '.runs[-5:]'
```

---

## Cost Estimate

**Free tier:**
- Edge TTS: Free (unlimited)
- Manim rendering: Free (local compute)
- YouTube API: 10,000 units/day (enough for 100+ uploads)
- Storage: Local (free)

**Paid options (optional):**
- Claude API for research: ~$1-5/week
- VPS for 24/7 automation: $5-10/month
- YouTube premium for analytics: $12/month

**Total: $0-20/month depending on needs**

---

## See Also

- **VIRAL_PROBLEM_GUIDE.md** - Finding viral problems
- **VIDEO_GENERATION_RULES.md** - Creating engaging videos
- **COMMANDS.md** - Manual generation commands
- **ADD_PROBLEMS.md** - Adding problems manually
