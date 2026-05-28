# 🎬 Enable Video Rendering

## Current Setup: Scripts Only (Fast Mode)

Your system currently generates **Manim scripts only** (~15-20 min), not full videos.

This is intentional to:
- Keep daily automation fast
- Stay within GitHub Actions free tier limits
- Allow you to review scripts before rendering

---

## Option 1: Render Existing Scripts Manually (Recommended)

### Render a Single Script:
```cmd
cd output\scripts
manim geometry_008.py -pql
```

**Quality Flags:**
- `-pql` = Preview quality, low resolution (fast test)
- `-pqm` = Medium quality (1-2 min per video)
- `-pqh` = High quality 1080p (5-10 min per video)
- `-pqk` = 4K quality (15-20 min per video)

### Render All Generated Scripts:
```cmd
cd output\scripts
for %f in (*.py) do manim %f -pqh
```

This will render all scripts in high quality to `output\videos\`

---

## Option 2: Enable Automatic Rendering (Slow Mode)

To make the daily automation render videos automatically:

### Step 1: Edit daily_math.py
Remove `--no-render` flag:

**Find this line:**
```python
f"{sys.executable} generate_supervised.py --count 2 --category {category} --no-render"
```

**Change to:**
```python
f"{sys.executable} generate_supervised.py --count 2 --category {category}"
```

### Step 2: Edit daily_physics.py
Same change - remove `--no-render` flag

### Step 3: Test
```cmd
python daily_math.py
```

**⚠️ Warning:** Full rendering takes **2-3 hours** for 20 videos!

---

## Option 3: Selective Rendering (Best of Both Worlds)

Generate scripts daily (fast), then render only high-quality ones:

### Create a script to render only A-grade videos:
```cmd
cd output\scripts
for /f "tokens=*" %f in ('findstr /m "Grade: A" *_quality_report.txt') do (
    set "script=%~nf"
    manim !script:~0,-15!.py -pqh
)
```

This renders only scripts with Grade A (90+ quality)

---

## Current Status

✅ **Scripts Generated**: 2 geometry videos
- `geometry_008.py` - The Area of a Heart (95/100, Grade A)
- `geometry_033.py` - The Shoelace Formula (95/100, Grade A)

📁 **Location**: `output\scripts\`

🎬 **Videos**: None yet (rendering disabled)

---

## Render Test Video Now

Let's test rendering with one of your generated scripts:

```cmd
cd output\scripts
manim geometry_008.py -pql
```

This will:
1. Render the video in low quality (fast test)
2. Save to `output\videos\geometry_008\`
3. Auto-open the video when complete

---

## Video Output Structure

When rendering is enabled, videos are saved to:
```
output\videos\
├── geometry_008\
│   ├── 480p15\
│   │   └── HeartAreaVisualization.mp4
│   └── partial_movie_files\
├── geometry_033\
│   └── ...
```

---

## Recommended Workflow

### Daily Automation (Current - Fast):
1. Generate 20 scripts at 9 AM (~15 min)
2. Review quality reports
3. Manually render best ones later

### Daily Automation (Full - Slow):
1. Generate 20 scripts at 9 AM (~15 min)
2. Render 20 videos (~2-3 hours)
3. Auto-upload to YouTube

### Hybrid (Best):
1. Generate scripts daily (fast)
2. Weekend batch: Render all A-grade scripts
3. Upload batch to YouTube

---

## Performance Comparison

| Mode | Time | Output | Best For |
|------|------|--------|----------|
| Scripts Only | 15-20 min | .py files | Daily testing |
| With Rendering (low) | 30-40 min | 480p videos | Quick preview |
| With Rendering (medium) | 1-1.5 hours | 720p videos | Draft quality |
| With Rendering (high) | 2-3 hours | 1080p videos | Production |
| With Rendering (4K) | 4-6 hours | 2160p videos | Premium |

---

## Test Rendering Now

Try rendering one of your generated scripts:

```cmd
cd C:\Users\nagan\OneDrive\Desktop\projects\manim-generator\output\scripts
manim geometry_008.py -pqh
```

The video will be saved to `output\videos\geometry_008\`

---

## Summary

**Current Setup**: ✅ Fast (scripts only)
**To Enable Videos**: Edit daily_math.py and daily_physics.py (remove --no-render)
**Recommended**: Keep fast mode, render manually or selectively

Your scripts are being generated successfully! You can render them anytime.