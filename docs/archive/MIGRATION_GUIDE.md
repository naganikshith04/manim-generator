# Migration Guide - Audio Update (May 27, 2026)

## What Changed?

**All videos now have audio narration by default.**

Previously, videos were silent animations. Now every video includes:
- ✅ Professional Edge TTS voiceover
- ✅ Auto-synced timing
- ✅ Multiple voice options
- ✅ Free (no API costs)

## Command Changes

### ❌ OLD Commands (Deprecated)

```bash
# These still work but generate videos WITHOUT audio
python daily_math.py
python daily_physics.py
python generate_supervised.py --count 5 --category geometry
```

### ✅ NEW Commands (Recommended)

```bash
# Use manim directly with the new templates
python -m manim -ql VIDEO_TEMPLATE.py VideoTemplate

# Or with your own script
cp VIDEO_TEMPLATE.py my_video.py
python -m manim -ql my_video.py MyVideoClass

# Working examples
python -m manim -ql generate_geo_001.py SquareInCircle
python -m manim -ql chem_002_voiceover.py GrapheneAtomCountVoiceover
```

## Code Changes

### Import Changes

**OLD:**
```python
from manim import *
```

**NEW:**
```python
from manim import *
from manim_voiceover import VoiceoverScene
from src.edge_tts_service import EdgeTTSService
```

### Class Definition Changes

**OLD:**
```python
class MyVideo(Scene):
    def construct(self):
        # animations
```

**NEW:**
```python
class MyVideo(VoiceoverScene):  # Changed base class!
    def construct(self):
        # Setup audio service
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        # animations with voiceover
```

### Animation Changes

**OLD (manual timing):**
```python
text = Text("Hello World")
self.play(Write(text))
self.wait(2)  # Manual timing - might be wrong!
self.play(FadeOut(text))
```

**NEW (auto-sync):**
```python
with self.voiceover(text="Hello World") as tracker:
    text = Text("Hello World")
    self.play(Write(text))
    # Automatically waits for narration to finish!
```

## Configuration Changes

### No Environment Variables Needed

**OLD (required for some services):**
```bash
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=***
GOOGLE_API_KEY=***
```

**NEW (Edge TTS is free):**
```bash
# No configuration needed!
# Just pip install edge-tts
```

### Voice Selection

**NEW feature:**
```python
# Choose your narrator
service = EdgeTTSService(voice='female_us')  # Default
service = EdgeTTSService(voice='male_us')    # Male US
service = EdgeTTSService(voice='female_uk')  # British female
service = EdgeTTSService(voice='male_uk')    # British male
```

## File Structure Changes

### New Files You Should Use

```
VIDEO_TEMPLATE.py              # Start here for new videos!
VIDEO_GENERATION_RULES.md      # How to make good videos
COMMANDS.md                     # Quick reference
```

### New Directory

```
media/voiceovers/              # Audio cache (auto-managed)
  ├── *.mp3                    # Cached narration files
  └── cache.json               # Cache metadata
```

## Migration Steps

### For a Single Script

1. **Copy your old script**
   ```bash
   cp my_old_video.py my_old_video_backup.py
   ```

2. **Update imports**
   ```python
   # Add these
   from manim_voiceover import VoiceoverScene
   from src.edge_tts_service import EdgeTTSService
   ```

3. **Change base class**
   ```python
   # Change from:
   class MyVideo(Scene):
   
   # To:
   class MyVideo(VoiceoverScene):
   ```

4. **Add audio service setup**
   ```python
   def construct(self):
       service = EdgeTTSService(voice='female_us')
       self.set_speech_service(service)
       # rest of code
   ```

5. **Wrap animations in voiceover**
   ```python
   # Change from:
   self.play(Write(text))
   self.wait(2)
   
   # To:
   with self.voiceover(text="Your narration") as tracker:
       self.play(Write(text))
   ```

6. **Test render**
   ```bash
   python -m manim -ql my_old_video.py MyVideo
   ```

### For Batch Scripts

**Instead of updating `daily_math.py` etc., use the new approach:**

```bash
# 1. Create individual video scripts from VIDEO_TEMPLATE.py
cp VIDEO_TEMPLATE.py math_problem_1.py
cp VIDEO_TEMPLATE.py math_problem_2.py
# ... etc

# 2. Edit each file with problem content

# 3. Render in batch
for script in math_problem_*.py; do
    python -m manim -ql "$script" "${script%.py}"
done
```

## Breaking Changes

### ⚠️ These Will Break

1. **Using Scene instead of VoiceoverScene**
   - Videos will render but have no audio
   - Update to VoiceoverScene

2. **Manual timing with self.wait()**
   - Still works but timing might be off
   - Use `with self.voiceover()` instead

3. **Hardcoded durations**
   ```python
   # OLD - Don't do this anymore
   self.wait(5)  # Assumes narration takes 5 seconds
   ```

4. **Old render commands**
   ```bash
   # These still work but don't use audio features
   python daily_math.py
   python generate_supervised.py
   ```

### ✅ These Still Work

1. **Manim animations** - All existing animation code works
2. **Layout and styling** - No changes needed
3. **Colors and fonts** - All the same
4. **Math expressions** - MathTex works as before

## Quick Reference

| Task | Old Command | New Command |
|------|-------------|-------------|
| Create video | `python daily_math.py` | `cp VIDEO_TEMPLATE.py my_video.py && python -m manim -ql my_video.py MyVideo` |
| Test setup | `python quickstart.bat` | `python -m manim -ql VIDEO_TEMPLATE.py VideoTemplate` |
| Render quality | N/A | `manim -ql` (low), `-qm` (med), `-qh` (high) |
| Base class | `Scene` | `VoiceoverScene` |
| Timing | `self.wait(2)` | `with self.voiceover(text="...")` |

## Troubleshooting

### "No audio in video"
**Problem:** Used `Scene` instead of `VoiceoverScene`  
**Solution:** Change base class to `VoiceoverScene`

### "Import error: manim_voiceover"
**Problem:** Missing dependency  
**Solution:** `pip install manim-voiceover edge-tts pydub`

### "Audio out of sync"
**Problem:** Mixed old timing (`self.wait()`) with voiceover  
**Solution:** Use only `with self.voiceover()` blocks

### "Old scripts don't have audio"
**Problem:** Scripts still use `Scene`  
**Solution:** Follow migration steps above or use new template

## Benefits of Migrating

✅ **Professional narration** - Sounds like a real person  
✅ **Perfect timing** - Audio and animations always match  
✅ **Faster iteration** - Audio cached, re-renders are fast  
✅ **No cost** - Edge TTS is completely free  
✅ **Multiple voices** - Choose the best narrator  
✅ **Auto subtitles** - .srt files generated automatically  

## Getting Help

- **Full guide:** `VIDEO_GENERATION_RULES.md`
- **Command reference:** `COMMANDS.md`
- **Technical details:** `AUDIO-SYNC-GUIDE.md`
- **Template:** `VIDEO_TEMPLATE.py`
- **Working examples:** `generate_geo_001.py`, `chem_002_voiceover.py`

---

**Bottom line:** Start with `VIDEO_TEMPLATE.py` for all new videos. It has everything set up correctly!
