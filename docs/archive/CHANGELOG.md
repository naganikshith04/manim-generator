# Changelog

## [Audio Sync Update] - May 27, 2026

### 🎉 Major Features Added

#### Edge TTS Integration
- **Free narration** for all videos using Microsoft Edge TTS
- No API keys or costs required
- Multiple voice options (US, UK, Australian accents)
- Automatic audio caching for fast re-renders

#### Automatic Audio-Video Synchronization
- `manim-voiceover` integration
- Perfect timing alignment automatically
- No manual duration calculations needed
- Word-level timing support (optional via Whisper)

#### New Templates & Documentation
- `VIDEO_TEMPLATE.py` - Default template for all new videos
- `VIDEO_GENERATION_RULES.md` - Complete best practices guide
- `COMMANDS.md` - Quick command reference
- `AUDIO-SYNC-GUIDE.md` - Technical documentation

### 🔧 Technical Changes

#### Core Integration
- Created `src/edge_tts_service.py` - Custom EdgeTTSService class
- Extends `manim-voiceover`'s SpeechService base class
- Returns absolute paths to prevent path duplication bug
- Includes required metadata fields (`input_text`, `input_data`)

#### Bug Fixes
1. **Path duplication bug** - Fixed cache_dir being prepended twice
2. **Missing metadata** - Added required fields for VoiceoverTracker
3. **Unicode encoding** - Removed special characters for Windows compatibility

#### Default Behavior Change
- **OLD:** Videos generated with `Scene` (no audio)
- **NEW:** Videos must use `VoiceoverScene` + `EdgeTTSService` (with audio)

### 📦 New Dependencies
```bash
pip install manim-voiceover edge-tts pydub
```

### 📁 New Files Created

```
manim-generator/
├── VIDEO_TEMPLATE.py              # ⭐ NEW - Default template
├── VIDEO_GENERATION_RULES.md      # ⭐ NEW - Best practices
├── COMMANDS.md                     # ⭐ NEW - Quick reference
├── CHANGELOG.md                    # ⭐ NEW - This file
├── AUDIO-SYNC-GUIDE.md            # ⭐ NEW - Technical guide
│
├── src/
│   ├── edge_tts_service.py        # ⭐ NEW - Edge TTS integration
│   ├── audio_sync_generator.py    # ⭐ NEW - Section-based audio
│   └── narration_generator_v2.py  # ⭐ NEW - Narration generation
│
└── examples/ (working examples)
    ├── generate_geo_001.py        # ⭐ NEW - Geometry with audio
    ├── chem_002_voiceover.py      # ⭐ NEW - Chemistry with audio
    ├── test_manim_voiceover.py    # ⭐ NEW - Test examples
    └── audio_sync_integration.py  # ⭐ NEW - Complete pipeline
```

### 🎬 Example Videos Generated

All videos are 1080x1920 (vertical/YouTube Shorts) with narration:

1. **Geometry** - Square Inside a Circle (geo_001)
2. **Probability** - The Monty Hall Problem (prob_001)
3. **Algebra** - Sum Equals Product Puzzle (algebra_001)
4. **Physics** - The Fastest Path Illusion (phys_001)
5. **Number Theory** - The Missing Number Trick (num_001)
6. **Combinatorics** - Handshakes at a Party (combinatorics_001)
7. **Chemistry** - The Graphene Atom Count (chem_002)

Average video duration: 30-60 seconds
Audio quality: Professional (Edge TTS neural voices)

### 🔄 Migration Guide

#### For Existing Scripts

**OLD (no audio):**
```python
from manim import *

class MyVideo(Scene):
    def construct(self):
        text = Text("Hello")
        self.play(Write(text))
        self.wait(2)
```

**NEW (with audio):**
```python
from manim import *
from manim_voiceover import VoiceoverScene
from src.edge_tts_service import EdgeTTSService

class MyVideo(VoiceoverScene):
    def construct(self):
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        with self.voiceover(text="Hello world") as tracker:
            text = Text("Hello")
            self.play(Write(text))
            # Auto-waits for narration!
```

#### For Batch Generation

**OLD:**
```bash
python generate_supervised.py --count 5 --category geometry
# Output: Scripts only, no audio
```

**NEW:**
```bash
# Use template for each video
cp VIDEO_TEMPLATE.py geometry_video.py
# Edit geometry_video.py
python -m manim -ql geometry_video.py GeometryVideo
# Output: Video with narration
```

### 📊 Performance Improvements

- **Audio caching:** Re-renders are 3-5x faster (audio reused if text unchanged)
- **Parallel generation:** Multiple videos can be generated in parallel
- **No API rate limits:** Edge TTS is free and unlimited

### 🐛 Known Issues

- SoX warning appears (safe to ignore - SoX is optional)
- Windows path handling requires absolute paths
- First render is slower (generates audio cache)

### 🔮 Future Improvements

- [ ] Batch generation script for multiple problems
- [ ] Integration with `generate_supervised.py` 
- [ ] Word-level timing with Whisper (optional)
- [ ] Custom voice training support
- [ ] Subtitle styling options

### 📚 Resources

- Official manim-voiceover docs: https://voiceover.manim.community/
- Edge TTS voices: Built-in to EdgeTTSService
- Manim Community: https://www.manim.community/

---

## Previous Versions

### [1.0.0] - Original Release
- Basic Manim script generation
- Claude + Gemini validation
- No audio support
- Manual timing required

---

**Note:** This project now prioritizes videos WITH audio narration. All new videos should use `VoiceoverScene` + `EdgeTTSService`.
