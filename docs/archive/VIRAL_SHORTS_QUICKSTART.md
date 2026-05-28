# 🔥 Viral Shorts Generator - Quick Start

## What Changed?

**OLD:** Generic educational videos (slow, text-heavy, boring)  
**NEW:** Viral shorts/reels (fast, visual, catchy!) 🚀

---

## 🎯 What You Get

### Optimized For:
- ✅ TikTok
- ✅ Instagram Reels  
- ✅ YouTube Shorts

### Key Features:
- **3-second hook** (grab attention instantly!)
- **Visual-first** (shapes > text)
- **Fast-paced** (no dead time)
- **Viral validation** (scored 0-100)
- **Auto-retry** (until viral-worthy)

---

## 🚀 Quick Test (2 Minutes)

```bash
cd "/mnt/c/Users/nagan/OneDrive/Desktop/projects/manim-generator"

# Generate 1 viral short
python generate_viral_shorts.py --test
```

**What happens:**
1. Selects a problem
2. Generates script with viral optimization
3. Validates viral potential (70/100 minimum)
4. If score < 70 → retry (up to 3 attempts)
5. Renders video
6. Shows viral score + breakdown

**Expected output:**
```
🔥 VIRAL SHORTS GENERATION
...
[2/5] Validating viral potential...
  Score: 85/100
  Grade: B
  Viral Potential: MEDIUM-HIGH
  Breakdown: {'hook': 22, 'visual': 18, 'pacing': 18, 'mobile': 14, 'surprise': 7, 'energy': 6}
✓ APPROVED: Viral score 85/100
...
✓ SUCCESS!
```

---

## 📊 What's Different from Old Pipeline?

### OLD (`generate_supervised.py`):
```
Hook: 8 seconds (too slow!)
Text-heavy (paragraphs of explanation)
Slow animations (wait(3-5))
Educational focus (accuracy > engagement)
No viral validation

Result: ❌ Boring, won't go viral
```

### NEW (`generate_viral_shorts.py`):
```
Hook: 3 seconds (instant grab!)
Visual-first (shapes, not text)
Fast animations (wait(0.5-1.5))
Viral focus (surprise > completeness)
Validated for viral potential (70/100 minimum)

Result: ✅ Engaging, shareable
```

---

## 🎯 Viral Scoring System

### Breakdown (100 points total):

| Component | Points | What It Checks |
|-----------|--------|----------------|
| **Hook** | 25 | Grabs attention in 3s? |
| **Visual** | 20 | Shapes > Text? |
| **Pacing** | 20 | Fast enough? No long waits? |
| **Mobile** | 15 | Readable on small screen? |
| **Surprise** | 10 | Visual transformations? |
| **Energy** | 10 | High-energy effects? |

### Grades:

- **90-100 (A):** HIGH viral potential 🔥🔥🔥
- **80-89 (B):** MEDIUM-HIGH potential 🔥🔥
- **70-79 (C):** MEDIUM potential 🔥
- **60-69 (D):** LOW-MEDIUM (retry!)
- **<60 (F):** LOW (rejected, auto-retry)

---

## 📋 Usage Examples

### Generate 1 Video (Test):
```bash
python generate_viral_shorts.py --test
```

### Generate 10 Geometry Shorts:
```bash
python generate_viral_shorts.py --count 10 --category geometry
```

### Generate Without Rendering (Fast):
```bash
python generate_viral_shorts.py --count 5 --no-render
```

### Custom Duration (45s):
```bash
python generate_viral_shorts.py --count 1 --duration 45.0
```

---

## 🔍 Output Files

For each video (e.g., `geometry_015`):

```
output/
├── scripts/
│   └── geometry_015_attempt1.py     # Viral-optimized Manim script
├── audio/
│   └── geometry_015_narration.mp3   # Generated narration
└── videos/
    └── geometry_015/
        └── 1920p60/
            ├── MathShort_geometry_015.mp4      # Rendered (no audio)
            └── geometry_015_VIRAL.mp4          # Final merged ✅
```

---

## 🎬 What Makes It Viral?

### Example: Geometry Problem

**OLD Approach (Boring):**
```
HOOK (8s):
  "Here is an interesting geometry problem we will explore"
  [Slow fade-in of title]
  [wait(5)]

PROBLEM (14s):
  [Wall of text explaining problem]
  [Static diagram]

SOLUTION (26s):
  "First we calculate X, then Y, then Z..."
  [Text-heavy steps]
```

**NEW Approach (Viral):**
```
HOOK (3s):
  [Circle INSTANTLY appears, HUGE]
  [Rotates fast]
  "Wait... WHAT?!" [Big yellow text]

PROBLEM (15s):
  [Circle transforms into square]
  "Which is BIGGER?" [6 words max]
  [Constant motion]

SOLUTION (35s):
  [Fast visual steps]
  "Watch..." [transform]
  "Now THIS..." [transform]
  [No long waits]

PAYOFF (7s):
  [BIG reveal with Flash effect]
  "THEY'RE EQUAL!" [Huge gold text]
```

**Result:** Hook grabs attention, keeps moving, satisfying payoff!

---

## ⚙️ Configuration

### Adjust Viral Threshold:

Edit `src/shorts_quality_validator.py`:
```python
self.min_viral_score = 70  # Change to 60, 70, 80
```

### Change Voice:

Edit `generate_viral_shorts.py`:
```python
voice_gen = TimedVoiceGenerator(voice='male_us')  # or 'female_uk'
```

### Max Retry Attempts:

Edit `generate_viral_shorts.py`:
```python
self.max_attempts = 3  # Change to 2, 3, 5
```

---

## 🔧 Troubleshooting

### Issue: All attempts score < 70

**Cause:** Problem not viral-worthy

**Solution:**
1. Check problem quality (see `SHORTS_PROBLEM_STANDARDS.md`)
2. Lower threshold temporarily: `min_viral_score = 60`
3. Try different category (geometry > algebra for virality)

### Issue: Videos too slow

**Cause:** Claude not following pacing rules

**Solution:** Already optimized in prompt! But if needed:
- Increase temperature: `temperature=0.9` (more creative)
- Add more pacing examples to prompt

### Issue: Text too small on mobile

**Cause:** Font size < 40

**Solution:** Validator catches this! If score low on 'mobile', it will retry.

---

## 📊 Compare Old vs New

### Test Both:

```bash
# OLD pipeline
python generate_supervised.py --count 1 --category geometry

# NEW pipeline
python generate_viral_shorts.py --count 1 --category geometry
```

### Compare:

| Metric | OLD | NEW |
|--------|-----|-----|
| Hook speed | 8s | 3s ✅ |
| Viral score | N/A | 70-90 ✅ |
| Text amount | High | Low ✅ |
| Pacing | Slow | Fast ✅ |
| Visual priority | 50% | 80% ✅ |
| Shareable | ❌ | ✅ |

---

## 🎯 Daily Automation

### Replace Old Pipeline:

**OLD:**
```bat
python generate_supervised.py --count 20
```

**NEW:**
```bat
python generate_viral_shorts.py --count 20 --duration 60.0
```

### Benefits:
- ✅ All videos validated for viral potential
- ✅ Auto-retry until viral-worthy
- ✅ Consistent quality (70+ score)
- ✅ Mobile-optimized
- ✅ Fast-paced

---

## 📈 Performance Expectations

### Generation Time:

**Per video (with rendering):**
- Attempt 1: ~2-3 minutes
- If retry needed: +2 minutes per attempt
- **Average:** 3-4 minutes per video

**Batch (20 videos):**
- Best case (no retries): ~50-60 min
- Average (some retries): ~70-90 min

### Quality Metrics:

**Expected viral scores:**
- Geometry/Probability: 75-90 (HIGH)
- Number Theory: 70-85 (MEDIUM-HIGH)
- Algebra: 65-80 (MEDIUM)

**Retry rate:**
- Good problems: 0-10% retry
- Average problems: 20-30% retry
- Weak problems: 50%+ retry (flag for removal!)

---

## 🎓 Understanding the Scores

### Breakdown Example:

```
Score: 85/100 (Grade: B)
Viral Potential: MEDIUM-HIGH

Breakdown:
  hook: 22/25      ← Great instant grab!
  visual: 18/20    ← Good shape-to-text ratio
  pacing: 18/20    ← Fast enough
  mobile: 14/15    ← Very readable
  surprise: 7/10   ← Has some visual magic
  energy: 6/10     ← Could use more Flash/effects
```

**How to improve:**
- Add more Flash() effects → +energy
- More Transform() animations → +surprise
- Bigger font sizes → +mobile
- Faster run_time → +pacing

---

## 🔥 Next Steps

### 1. Test Right Now:
```bash
python generate_viral_shorts.py --test
```

### 2. Compare with Old Video:
Watch both `geometry_038_FINAL.mp4` (old) and new viral short

### 3. Generate Batch:
```bash
python generate_viral_shorts.py --count 10 --category geometry
```

### 4. Review Scores:
Check `viral_shorts_*.json` for detailed breakdown

### 5. Replace Daily Automation:
Update your scheduler to use `generate_viral_shorts.py`

---

## 📚 Additional Resources

1. **`SHORTS_PROBLEM_STANDARDS.md`** - How to pick viral problems
2. **`src/shorts_prompt_generator.py`** - Viral prompt structure
3. **`src/shorts_quality_validator.py`** - Scoring logic
4. **`VIRAL_SHORTS_QUICKSTART.md`** - This file

---

## 💡 Pro Tips

### Tip 1: Start with Best Categories
```bash
# Geometry is most visual → highest viral scores
python generate_viral_shorts.py --count 10 --category geometry
```

### Tip 2: Review Rejects
If videos get rejected (score < 70), check:
- Is the problem visual enough?
- Does it have a surprising twist?
- Can it be explained in 60s?

### Tip 3: Batch Review
Generate scripts without rendering first:
```bash
python generate_viral_shorts.py --count 20 --no-render
```
Review scripts, then render only the best ones.

### Tip 4: Track Scores
Keep a spreadsheet:
- Problem ID | Viral Score | Attempt Count | Notes
- Flag problems that consistently score < 70

---

## ✅ Success Checklist

After running `--test`, verify:

- [ ] Video generated successfully
- [ ] Viral score >= 70
- [ ] Hook happens in first 3 seconds
- [ ] Minimal text (no walls of text)
- [ ] Fast pacing (no long waits)
- [ ] Visual surprise (transformations/effects)
- [ ] Readable on mobile
- [ ] Would you share it?

If YES to all → **You're ready for viral shorts!** 🔥

---

**Go test it now:**
```bash
python generate_viral_shorts.py --test
```

**Let's make some viral content! 🚀🔥**
