# 🎵 Audio Sync Guide - Perfect Narration-Animation Synchronization

## Problem Solved

**Before:** Narration audio and Manim animations were out of sync because:
- One continuous audio file with unknown section durations
- Hardcoded `wait()` times in Manim scripts
- No way to measure actual TTS audio duration

**After:** Perfect synchronization through:
- ✅ Section-based audio generation (hook, problem, solution, answer)
- ✅ Measured actual audio durations per section
- ✅ Manim scripts that adapt to real audio timing
- ✅ Automated pipeline from problem → synced video

---

## Quick Start

### 1. Install Dependencies

```bash
pip install edge-tts pydub
```

### 2. Run Complete Pipeline

```bash
python audio_sync_integration.py --test
```

This will:
1. Generate section-based narration
2. Create separate audio files per section
3. Measure actual durations
4. Output timing configuration for Manim

### 3. Generate Synced Manim Script

```bash
python generate_synced_manim.py
```

### 4. Render Video

```bash
manim -pql output/scripts/geometry_018_synced.py MathShort_geometry_018
```

---

## Architecture

### New Modules

```
manim-generator/
├── src/
│   ├── narration_generator_v2.py    # Section-based narration
│   └── audio_sync_generator.py      # Synced audio generation
├── audio_sync_integration.py        # Complete pipeline
├── generate_synced_manim.py         # Manim script generator
└── output/
    └── audio_sync/
        ├── {id}_hook.mp3            # Section audio files
        ├── {id}_problem.mp3
        ├── {id}_solution.mp3
        ├── {id}_answer.mp3
        └── {id}_manim_timing.json   # Timing configuration
```

### Data Flow

```
Problem Dict
    ↓
[NarrationGeneratorV2]
    ↓
Section-Based Narration
    {hook, problem, solution, answer}
    ↓
[AudioSyncGenerator]
    ↓
Separate Audio Files + Measured Durations
    ↓
[SyncedManimGenerator]
    ↓
Manim Script with Perfect Timing
    ↓
[Manim Render]
    ↓
Synchronized Video! 🎉
```

---

## How It Works

### 1. Section-Based Narration

**Old Way:**
```python
narration = "Hook text. Problem text. Solution text. Answer text."
# One continuous blob, unknown section boundaries
```

**New Way:**
```python
sections = {
    'hook': "Hook text.",
    'problem': "Problem text.",
    'solution': "Solution text.",
    'answer': "Answer text."
}
# Clean separation, measurable sections
```

### 2. Measured Audio Durations

**Old Way:**
```python
# Estimate: ~150 words/minute
duration = (word_count / 150) * 60  # WRONG!
# Edge TTS speaks at variable speed
```

**New Way:**
```python
# Generate audio, then measure actual duration
audio = AudioSegment.from_mp3("hook.mp3")
duration = len(audio) / 1000.0  # ACCURATE!
```

### 3. Dynamic Manim Timing

**Old Way:**
```python
self.play(Write(text), run_time=2)
self.wait(6)  # Hope this matches audio! 🤞
```

**New Way:**
```python
# Load measured timing
with open('timing.json') as f:
    timing = json.load(f)

animation_time = 2.0
self.play(Write(text), run_time=animation_time)

# Wait exactly for remaining audio
remaining = timing['hook']['duration'] - animation_time
self.wait(remaining)  # PERFECT SYNC! ✅
```

---

## Usage Examples

### Example 1: Basic Integration

```python
from pathlib import Path
from src.narration_generator_v2 import NarrationGeneratorV2
from src.audio_sync_generator import AudioSyncGenerator

# Your problem
problem = {
    'title': 'Pythagorean Theorem Proof',
    'category': 'geometry',
    'problem_statement': 'Prove a² + b² = c² using visual squares',
    'solution_steps': [
        'Draw a square with side (a+b)',
        'Place four right triangles inside',
        'Identify the inner square with side c',
        'Calculate areas to derive the formula'
    ],
    'answer': 'a² + b² = c²'
}

# Generate narration
narration_gen = NarrationGeneratorV2()
sections = narration_gen.generate_sections(problem)

# Generate synced audio
audio_gen = AudioSyncGenerator()
timing_results = audio_gen.generate_sectioned_audio(
    narration_sections=sections,
    output_dir=Path("output/audio_sync"),
    problem_id="pythagorean_proof"
)

# Create Manim config
config_path = audio_gen.create_manim_audio_config(
    timing_data=timing_results,
    output_file=Path("output/audio_sync/pythagorean_proof_timing.json")
)

print(f"✓ Timing config ready: {config_path}")
```

### Example 2: Complete Automation

```python
from audio_sync_integration import generate_synced_audio_for_problem

# One function does everything
results = generate_synced_audio_for_problem(
    problem=your_problem,
    problem_id="custom_id",
    output_base_dir=Path("output/audio_sync")
)

print(f"Total video duration: {results['total_duration']:.2f}s")
print(f"Manim config: {results['manim_config_path']}")
```

### Example 3: Manim Script Integration

```python
from manim import *
import json

class MyMathShort(Scene):
    def construct(self):
        # Load timing
        with open('geometry_018_manim_timing.json') as f:
            timing = json.load(f)
        
        # Hook section
        hook_duration = timing['hook']['duration']
        title = Text("The Title")
        
        self.play(Write(title), run_time=1.5)
        self.wait(hook_duration - 1.5)  # Perfect sync!
        self.play(FadeOut(title))
```

---

## Timing Configuration Format

**Example `geometry_018_manim_timing.json`:**

```json
{
  "hook": {
    "start_time": 0.0,
    "duration": 7.32,
    "end_time": 7.32,
    "audio_file": "output/audio_sync/geometry_018_hook.mp3"
  },
  "problem": {
    "start_time": 7.32,
    "duration": 12.58,
    "end_time": 19.90,
    "audio_file": "output/audio_sync/geometry_018_problem.mp3"
  },
  "solution": {
    "start_time": 19.90,
    "duration": 21.45,
    "end_time": 41.35,
    "audio_file": "output/audio_sync/geometry_018_solution.mp3"
  },
  "answer": {
    "start_time": 41.35,
    "duration": 9.67,
    "end_time": 51.02,
    "audio_file": "output/audio_sync/geometry_018_answer.mp3"
  },
  "total_duration": 51.02
}
```

---

## Advanced: Using Manim `add_sound()`

For even more precise sync, use Manim's native audio support:

```python
class SyncedWithNativeAudio(Scene):
    def construct(self):
        with open('timing.json') as f:
            timing = json.load(f)
        
        # Add each section's audio at precise timestamp
        self.add_sound(
            timing['hook']['audio_file'],
            time_offset=timing['hook']['start_time']
        )
        self.add_sound(
            timing['problem']['audio_file'],
            time_offset=timing['problem']['start_time']
        )
        # ... etc
        
        # Your animations will run alongside audio
        # Use timing data to coordinate visual changes
```

---

## Benefits

✅ **Perfect Sync**: Audio and visuals always match  
✅ **Flexible**: Works with any TTS voice/speed  
✅ **Measurable**: Know exact durations before rendering  
✅ **Maintainable**: Change narration → timing auto-updates  
✅ **Professional**: No more awkward pauses or rushed sections  

---

## Migration Guide

### Updating Existing Scripts

**Before:**
```python
# Old generate_supervised.py flow
narration = generate_full_script(problem)
audio_file = generate_voice(narration)  # One file
manim_script = generate_script(problem)  # Hardcoded timing
```

**After:**
```python
# New flow with sync
sections = narration_gen.generate_sections(problem)
timing_results = audio_gen.generate_sectioned_audio(sections, ...)
manim_config = audio_gen.create_manim_audio_config(timing_results, ...)
manim_script = synced_gen.generate_script(problem, timing_file=manim_config)
```

---

## Troubleshooting

### Issue: Timing file not found

**Solution:**
```bash
# Run integration pipeline first
python audio_sync_integration.py --problem-id your_id
```

### Issue: Audio not playing in rendered video

**Solution:**
Use `manim -p` (preview) flag, or manually merge audio with ffmpeg:

```bash
ffmpeg -i video.mp4 -i audio.mp3 -c:v copy -c:a aac output.mp4
```

### Issue: Sections too long/short

**Solution:**
Adjust narration text in `narration_generator_v2.py`:
- Shorten/expand hook, problem, solution, or answer templates
- Regenerate audio → timing auto-updates

---

## Next Steps

1. **Test the pipeline:** Run `audio_sync_integration.py --test`
2. **Integrate with existing:** Update `generate_supervised.py` to use new modules
3. **Customize:** Modify narration templates in `narration_generator_v2.py`
4. **Batch process:** Apply to all existing problems

---

## Files Reference

| File | Purpose |
|------|---------|
| `src/narration_generator_v2.py` | Section-based narration generation |
| `src/audio_sync_generator.py` | Audio file generation + duration measurement |
| `audio_sync_integration.py` | Complete pipeline runner |
| `generate_synced_manim.py` | Manim script generator with timing |
| `AUDIO-SYNC-GUIDE.md` | This guide |

---

## Credits

Built on top of:
- **Manim** - Animation engine
- **Edge TTS** - Free Microsoft TTS
- **pydub** - Audio processing

---

**Status:** ✅ Ready for production

**Questions?** Check the example scripts or run the test pipeline.
