# Manim Generator — Pipeline V2

Visual-only Manim animations + decoupled audio + burned-in CC subtitles.
**Status: LIVE as of June 13, 2026. Cron fires daily at 2 AM SGT.**

---

## Architecture

```
Problem
  ↓
Gemini (gemini-3-flash-preview)       →  narration script (~140 words, plain text)
  ↓
edge-tts (en-US-AriaNeural)           →  audio.mp3 + word-level SRT (4 words/cue)
  ↓
Claude Bedrock (claude-sonnet-4-5)    →  visual-only Manim code
                                          • plain Scene — no VoiceoverScene
                                          • NO narration text overlays
                                          • pure math visuals timed to audio duration
  ↓
Manim                                 →  silent.mp4 (1080×1920, 60fps)
  ↓
Gemini Vision (gemini-3-flash-preview) → frame validation (≥8/15 to pass)
  ↓
ffmpeg                                →  final.mp4
                                          • silent.mp4 + audio.mp3 + burned-in SRT
                                          • FontSize=8 (≈53px on 1920p, bottom-center)
                                          • white bold, black outline, semi-transparent bg
  ↓
YouTube upload (Claude-generated title/desc/hashtags)
```

---

## Models

| Task | Model |
|---|---|
| Problem curation / scoring | `gemini-3-flash-preview` |
| Narration script | `gemini-3-flash-preview` |
| Manim code generation | `us.anthropic.claude-sonnet-4-5-20250929-v1:0` (Bedrock) |
| Frame visual validation | `gemini-3-flash-preview` |
| YouTube metadata (title/desc/tags) | `us.anthropic.claude-sonnet-4-5-20250929-v1:0` (Bedrock) |
| Audio | `edge-tts` → `en-US-AriaNeural` (free, no API key) |

---

## Key Files

```
daily_pipeline_v2.py              ← main entry point
src/narration_generator_v2.py     ← Gemini narration script
src/audio_generator_v2.py         ← edge-tts → mp3 + SRT (4 words/cue)
src/code_generator_v2.py          ← Claude visual-only Manim code
src/visual_validator_v2.py        ← Gemini Vision frame check (google.genai SDK)
src/video_assembler_v2.py         ← ffmpeg: video + audio + burned-in subs
data/pipeline_v2_cache.json       ← generated problem lookup (uploader uses this)
```

---

## Usage

```bash
# Normal daily run (3 videos: geometry, algebra, probability)
python daily_pipeline_v2.py

# Custom categories
python daily_pipeline_v2.py --categories geometry probability number_theory

# Test without uploading
python daily_pipeline_v2.py --no-upload

# Fast test — skip Gemini Vision validation
python daily_pipeline_v2.py --no-upload --skip-validate
```

---

## Cron

Job ID: `e89d8711-c292-4f5b-a84c-27eed98ee900`
Schedule: **daily 2 AM SGT**
Name: Manim Daily 3 Videos V2 (2 AM)

---

## Subtitle Tuning

Subtitles use ffmpeg `subtitles` filter with libass. Scale formula:

```
rendered_px = FontSize × (video_height / PlayResY_default)
            = FontSize × (1920 / 288)
            = FontSize × 6.67
```

| FontSize | Rendered on 1920p |
|---|---|
| 8 | ~53px ← current (validated Jun 13) |
| 10 | ~67px |
| 6 | ~40px |

Change in `src/video_assembler_v2.py` → `SUBTITLE_STYLE`.
Also `WORDS_PER_CUE` in `src/audio_generator_v2.py` controls words shown at once (currently 4).

**MarginV** (script units from bottom):
- `MarginV=75` → ~500px from bottom — sits above YouTube Shorts UI overlay (channel name/title/buttons ~300-350px)
- Do NOT go below 60 or subtitles will hide under the YouTube overlay on phone

**Manim frame zones:**
- `y > -2.5` → safe for visuals (top 65%)
- `y < -2.5` → reserved for subtitles + YouTube overlay — keep empty

---

## YouTube Metadata Rules

- **Title**: Claude generates from `problem.hook` — never the internal problem_id
- **Hashtags**: Always start with `#Shorts` (YouTube shows first 3 above Shorts title)
- **Fallback title**: `hook[:57]` if Claude Bedrock unavailable
- **Problem cache**: `data/pipeline_v2_cache.json` — uploader checks here first, then `data/problems.json`

---

## What Was Broken in V1 (daily_3_auto.py)

| Bug | Root Cause | Fix |
|---|---|---|
| `KeyError: 'solution_steps'` | problem_curator returns `solution_outline` | both keys handled |
| Titles like "Math Problem prob_009" | `load_problem_metadata` only read static `problems.json`, AI problems not there | pipeline_v2_cache.json + uploader checks it |
| Subtitles covering entire screen | `FontSize=20` → 133px rendered on 1920p | `FontSize=8` → 53px |
| `FutureWarning` on every run | `google.generativeai` deprecated | migrated to `google.genai` |
| Hashtags not working | `#Shorts` not first | always first now |
| 0/8 cron runs successful | all of the above | all fixed |
