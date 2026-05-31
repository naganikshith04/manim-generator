# New Features - Edge TTS Voiceover Generation

**Added:** May 31, 2026  
**Script:** `generate_by_category.py`

---

## 🎙️ What's New?

A new streamlined video generation method using **Manim VoiceoverScene** with **Edge TTS** (free text-to-speech).

### Key Differences from Supervised Generation

| Feature | `generate_supervised.py` | `generate_by_category.py` (NEW) |
|---------|-------------------------|--------------------------------|
| **AI Validation** | ✅ Claude + Gemini Vision | ❌ No validation |
| **Quality Control** | ✅ 70/100 minimum score | ❌ No scoring |
| **Voice Generation** | Edge TTS (pre-generated) | Edge TTS (inline voiceover) |
| **Speed** | Slower (validation loops) | Faster (direct render) |
| **Use Case** | High-quality production | Quick content generation |
| **Retry Logic** | Up to 3 attempts | No retries |
| **Output Quality** | Validated & polished | Raw but functional |

---

## 🚀 Usage

### Basic Command

```bash
python generate_by_category.py --category dsa --count 1 --quality qh
```

### Parameters

- `--category` (required): Category name
  - Math: `geometry`, `algebra`, `probability`, `number_theory`, `combinatorics`, `logic_puzzles`
  - CS: `dsa` (Data Structures & Algorithms)
  - Science: `chemistry`, `physics`

- `--count` (optional): Number of videos to generate (default: 5)

- `--quality` (optional): Render quality (default: ql)
  - `ql` = Low quality (fast)
  - `qm` = Medium quality
  - `qh` = High quality (recommended)

---

## 📊 Available Categories

Based on current problem database:

```
Category          Problems    Recommended Daily Count
──────────────────────────────────────────────────────
geometry          47          5-10 videos
probability       24          3-5 videos
number_theory     24          3-5 videos
dsa               30          5 videos ⭐ NEW
chemistry         15          2-3 videos ⭐ NEW
combinatorics     11          2 videos
logic_puzzles     12          2 videos
physics           8           1-2 videos ⭐ NEW
algebra           2           1 video
──────────────────────────────────────────────────────
TOTAL            173          24-35 videos/day possible
```

---

## 🎯 Example Workflows

### Quick DSA Video

```bash
# Generate 1 high-quality DSA video
python generate_by_category.py --category dsa --count 1 --quality qh

# Output: media/videos/generated_dsa_*/1920p15/Video_dsa_*.mp4
```

### Chemistry Batch

```bash
# Generate 5 chemistry videos (medium quality)
python generate_by_category.py --category chemistry --count 5 --quality qm
```

### Physics Series

```bash
# Generate all available physics videos (high quality)
python generate_by_category.py --category physics --count 8 --quality qh
```

### Mixed STEM Content

```bash
# Morning: DSA
python generate_by_category.py --category dsa --count 3 --quality qh

# Afternoon: Chemistry
python generate_by_category.py --category chemistry --count 3 --quality qh

# Evening: Physics
python generate_by_category.py --category physics --count 2 --quality qh
```

---

## 🎨 How It Works

### 1. Problem Selection
- Loads problems from `data/problems.json`
- Filters by specified category
- Selects first N problems (based on `--count`)

### 2. Script Generation
- Creates temporary Manim script with VoiceoverScene
- Embeds Edge TTS service
- Structures content: Hook → Problem → Solution → Answer
- Vertical format (1080x1920 for Shorts)

### 3. Rendering
- Renders directly with Manim
- Uses inline voiceover (no separate audio file)
- Applies specified quality setting

### 4. Output
- Saves to: `media/videos/generated_{problem_id}/`
- Filename: `Video_{problem_id}.mp4`
- No audio merge needed (voiceover baked in)

---

## 📁 Output Structure

```
media/
└── videos/
    ├── generated_dsa_001/
    │   └── 1920p15/
    │       └── Video_dsa_001.mp4
    ├── generated_chemistry_001/
    │   └── 1920p15/
    │       └── Video_chemistry_001.mp4
    └── generated_physics_001/
        └── 1920p15/
            └── Video_physics_001.mp4
```

---

## ⚡ Performance

**Speed Comparison:**

| Method | Videos | Time | Quality Control |
|--------|--------|------|----------------|
| Supervised (validated) | 1 | ~3-5 min | ✅ Yes |
| Direct (new method) | 1 | ~1-2 min | ❌ No |
| **Speedup** | | **2-3x faster** | |

**When to Use Each:**

- **Use Supervised (`generate_supervised.py`):**
  - Production-quality content
  - YouTube channel main content
  - When quality matters most
  
- **Use Direct (`generate_by_category.py`):**
  - Quick content testing
  - Experimenting with new categories
  - High-volume, lower-stakes content
  - Social media drafts

---

## 🔧 Integration with Existing Workflow

### Option 1: Hybrid Approach

```bash
# High-quality main content (supervised)
python generate_supervised_parallel.py --count 5 --workers 3 --category geometry

# Quick supplementary content (direct)
python generate_by_category.py --category dsa --count 3 --quality qh
python generate_by_category.py --category chemistry --count 2 --quality qh
```

### Option 2: Category-Specific Strategy

```bash
# Math categories: Use supervised (high quality needed)
python generate_supervised.py --count 5 --category probability

# STEM categories: Use direct (faster, still good)
python generate_by_category.py --category dsa --count 5 --quality qh
python generate_by_category.py --category physics --count 2 --quality qh
```

---

## 📤 Upload

Videos work with existing upload system:

```bash
# Move to output/videos/ first
mkdir -p output/videos/dsa_001
cp media/videos/generated_dsa_001/1920p15/Video_dsa_001.mp4 output/videos/dsa_001/dsa_001_final.mp4

# Then upload normally
python upload_all_videos.py --privacy public
```

Or upload directly from media folder (update `upload_all_videos.py` to scan both locations).

---

## 🆕 New Categories Explained

### DSA (Data Structures & Algorithms)
**30 problems available**

Topics:
- Arrays, linked lists, stacks, queues
- Trees, graphs, hash tables
- Sorting, searching algorithms
- Dynamic programming
- Complexity analysis

Perfect for:
- Computer science students
- Coding interview prep
- Algorithm visualization

### Chemistry
**15 problems available**

Topics:
- Molecular structures
- Chemical reactions
- Stoichiometry
- Bonding and electrons
- Periodic table concepts

Perfect for:
- High school chemistry
- College prep
- Science enthusiasts

### Physics
**8 problems available**

Topics:
- Mechanics (motion, forces)
- Energy and work
- Waves and oscillations
- Thermodynamics basics
- Newtonian physics

Perfect for:
- Physics students
- Science education
- STEM content

---

## 🎯 Recommended Daily Mix

**New Suggested Distribution (30 videos/day):**

```bash
# Math Core (15 videos) - Supervised
python generate_supervised_parallel.py --count 5 --workers 3 --category geometry
python generate_supervised_parallel.py --count 5 --workers 3 --category probability
python generate_supervised_parallel.py --count 5 --workers 3 --category number_theory

# STEM Variety (15 videos) - Direct
python generate_by_category.py --category dsa --count 5 --quality qh
python generate_by_category.py --category chemistry --count 5 --quality qh
python generate_by_category.py --category physics --count 2 --quality qh
python generate_by_category.py --category combinatorics --count 3 --quality qh
```

**Benefits:**
- Math content: High quality (validated)
- STEM content: High volume (quick)
- Total: 30 videos in ~40-50 minutes
- Diverse audience appeal

---

## 🔄 Migration Path

**Gradually adopt the new method:**

**Week 1:** Test with 2-3 videos
```bash
python generate_by_category.py --category dsa --count 2 --quality qh
# Review quality, engagement
```

**Week 2:** Expand if successful
```bash
python generate_by_category.py --category dsa --count 5 --quality qh
python generate_by_category.py --category chemistry --count 3 --quality qh
```

**Week 3:** Full integration
```bash
# Update daily_batch_all_categories.py to include new method
```

---

## ⚠️ Limitations

**Compared to Supervised Method:**

1. **No quality validation** - Videos may have:
   - Layout issues
   - Timing problems
   - Content errors

2. **No retry logic** - If generation fails, it's done

3. **No Gemini Vision** - No visual layout checking

4. **Fixed template** - Less flexibility in script structure

**Best Practice:** Spot-check output before bulk uploading

---

## 🚀 Future Enhancements

Possible improvements:

1. **Add validation layer** to direct generation
2. **Parallel batch generation** for multiple categories
3. **Custom templates** per category type
4. **Auto-upload integration** from media folder
5. **Quality metrics** without full validation

---

## 📝 Summary

**New Method Benefits:**
- ✅ 2-3x faster generation
- ✅ Access to DSA, Chemistry, Physics
- ✅ Simple command interface
- ✅ Edge TTS voiceover built-in
- ✅ No separate audio files

**Trade-offs:**
- ❌ No AI quality validation
- ❌ No visual layout checking
- ❌ May need manual review

**Best For:**
- Quick content creation
- Testing new categories
- High-volume needs
- Supplementary content

---

**Questions?** Try it out:
```bash
python generate_by_category.py --category dsa --count 1 --quality qh
```

Check the output and see if it meets your needs!

---

*Last Updated: May 31, 2026*
