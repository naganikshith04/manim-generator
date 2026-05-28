# Video Generation Rules

## ⚠️ CRITICAL: Always Use VoiceoverScene

**NEVER use `Scene` - ALWAYS use `VoiceoverScene`**

### Why?

Videos without audio narration are incomplete. All educational videos MUST have:
- ✅ Edge TTS narration
- ✅ Auto-synced audio
- ✅ Step-by-step voiceover

### Wrong Way ❌

```python
from manim import *

class MyVideo(Scene):  # ❌ WRONG - No audio!
    def construct(self):
        # ...
```

### Right Way ✅

```python
from manim import *
from manim_voiceover import VoiceoverScene
from src.edge_tts_service import EdgeTTSService

class MyVideo(VoiceoverScene):  # ✅ CORRECT
    def construct(self):
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        with self.voiceover(text="Your narration") as tracker:
            # animations here
```

## Template

**Always start from:** `VIDEO_TEMPLATE.py`

```bash
cp VIDEO_TEMPLATE.py my_new_video.py
# Edit my_new_video.py with your content
manim -ql my_new_video.py MyVideoClass
```

## Standard Structure

Every video should have 4 sections with voiceover:

1. **Hook** (5-10s) - Engaging opening with title
2. **Problem** (10-15s) - Problem statement with visuals
3. **Solution** (20-30s) - Step-by-step explanation
4. **Answer** (5-10s) - Final answer and closing

## Voice Options

Available voices in EdgeTTSService:
- `female_us` (default) - Clear, professional
- `male_us` - Professional male
- `female_uk` - British female
- `male_uk` - British male
- `female_au` - Australian female
- `male_au` - Australian male

## Quality Checklist

Before rendering final version:

- [ ] Uses `VoiceoverScene` (not `Scene`)
- [ ] Has `EdgeTTSService` setup
- [ ] All 4 sections have voiceover
- [ ] Video format: 1080x1920 (vertical)
- [ ] Background: `#1a1a1a` (dark)
- [ ] Duration: 30-60 seconds
- [ ] Audio is auto-synced

## Rendering Commands

**Low quality (fast, for testing):**
```bash
manim -ql script.py ClassName
```

**High quality (final):**
```bash
manim -qh script.py ClassName
```

**With preview:**
```bash
manim -pql script.py ClassName
```

## Common Mistakes

❌ **Forgot to import VoiceoverScene**
```python
from manim import *  # Missing VoiceoverScene import!
```

✅ **Correct imports:**
```python
from manim import *
from manim_voiceover import VoiceoverScene
from src.edge_tts_service import EdgeTTSService
```

---

❌ **Forgot to setup service**
```python
class MyVideo(VoiceoverScene):
    def construct(self):
        # Missing: self.set_speech_service(...)
```

✅ **Always setup service:**
```python
class MyVideo(VoiceoverScene):
    def construct(self):
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
```

---

❌ **Using regular Scene methods**
```python
self.play(Write(text))
self.wait(2)  # No voiceover!
```

✅ **Wrap in voiceover context:**
```python
with self.voiceover(text="Narration here") as tracker:
    self.play(Write(text))
    # Auto-waits for narration!
```

## Default Settings

All these are configured in EdgeTTSService:

- **Voice:** female_us (Aria Neural)
- **Cache:** `media/voiceovers/` (auto-managed)
- **Format:** MP3
- **Sync:** Automatic (no manual timing needed)

## Audio Files

Generated audio is cached in:
```
media/voiceovers/
  ├── <hash1>.mp3  # Hook narration
  ├── <hash2>.mp3  # Problem narration
  ├── <hash3>.mp3  # Solution narration
  └── <hash4>.mp3  # Answer narration
```

Audio is auto-reused if text hasn't changed (fast re-renders).

## Troubleshooting

**Problem:** Video has no audio

**Solution:** Check that you:
1. Extended `VoiceoverScene` (not `Scene`)
2. Called `self.set_speech_service(EdgeTTSService())`
3. Used `with self.voiceover(text=...)` blocks

---

**Problem:** Audio and video out of sync

**Solution:** The EdgeTTSService handles sync automatically. If still out of sync:
1. Clear cache: `rm -rf media/voiceovers/*`
2. Re-render
3. Check that animations are inside `with self.voiceover()` blocks

---

**Problem:** Import errors

**Solution:**
```bash
# Install if missing:
pip install manim-voiceover edge-tts pydub
```

## See Also

- `AUDIO-SYNC-GUIDE.md` - Detailed audio sync documentation
- `RESEARCH_AUDIO_SYNC.md` - Community research findings
- `src/edge_tts_service.py` - EdgeTTS implementation
- `test_manim_voiceover.py` - Working examples
