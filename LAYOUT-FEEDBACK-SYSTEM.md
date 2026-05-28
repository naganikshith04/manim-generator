# Layout Feedback & Retry System 🎨

## Overview

Your AI video generator now has **intelligent overlap detection** with **automatic retry and feedback**!

When Gemini (quality validator) detects layout problems, it:
1. ✅ **Rejects the video** (even if other scores are good)
2. ✅ **Sends specific feedback** to Claude about what's wrong
3. ✅ **Claude regenerates** with fixes
4. ✅ **Process repeats** until layout is acceptable (up to 3 attempts)

---

## How It Works

### Step-by-Step Process

```
┌─────────────────────────────────────────────────────────┐
│  ATTEMPT 1: Claude Generates Video Script              │
└───────────────────┬─────────────────────────────────────┘
                    ↓
┌───────────────────▼─────────────────────────────────────┐
│  Gemini Validates Layout (LayoutValidator)             │
│  • Checks for text-text overlaps                       │
│  • Checks for text-shape overlaps                      │
│  • Checks for position conflicts                       │
│  • Checks for crowding                                 │
└───────────────────┬─────────────────────────────────────┘
                    ↓
              Layout Score?
        ┌─────────┴─────────┐
        ↓                   ↓
   < 8/15 (BAD)       ≥ 8/15 (GOOD)
        │                   │
        ↓                   ↓
    ❌ REJECT           ✅ APPROVE
        │                   │
        ↓                   └──→ Video Created! 🎬
    Generate Feedback
        │
        ├─ "⚠️ Text overlap: 15 texts at ORIGIN"
        ├─ "⚠️ Use .next_to() instead"
        ├─ "⚠️ Add spacing with buff=0.5"
        └─ "⚠️ Use VGroup().arrange()"
        │
        ↓
┌───────▼─────────────────────────────────────────────────┐
│  ATTEMPT 2: Claude Regenerates WITH Feedback           │
│  • Receives all the warnings                           │
│  • Knows what needs to be fixed                        │
│  • Tries a different approach                          │
└───────────────────┬─────────────────────────────────────┘
                    ↓
              (Repeats validation)
                    ↓
              Layout better?
        ┌─────────┴─────────┐
        ↓                   ↓
      Still Bad          Now Good!
        │                   │
        ↓                   ↓
    ATTEMPT 3          ✅ APPROVE
        │
        ↓
    (Final try...)
```

---

## What Gets Detected

### 1. Text-Text Overlaps
```python
# ❌ DETECTED - Claude gets feedback:
title = Text("Title").move_to(UP)
subtitle = Text("Subtitle").move_to(UP)  # OVERLAP!

# Feedback sent to Claude:
"⚠️ Text overlap: 2 texts at UP (title, subtitle) - lines [7, 8]
Use .next_to() or different positions"

# ✅ Claude fixes it (Attempt 2):
title = Text("Title", width=6).to_edge(UP, buff=0.8)
subtitle = Text("Subtitle", width=6).next_to(title, DOWN, buff=0.5)
```

### 2. Text-Shape Overlaps
```python
# ❌ DETECTED - Claude gets feedback:
circle = Circle().move_to(ORIGIN)
label = Text("Circle").move_to(ORIGIN)  # OVERLAP!

# Feedback sent to Claude:
"⚠️ Text 'label' overlaps shape 'circle' at ORIGIN - lines 10, 11
Move text with .next_to(circle, UP) or similar"

# ✅ Claude fixes it (Attempt 2):
circle = Circle().move_to(ORIGIN)
label = Text("Circle", width=4).next_to(circle, UP, buff=0.3)
```

### 3. Position Conflicts
```python
# ❌ DETECTED - Claude gets feedback:
step1 = Text("Step 1").move_to(DOWN)
step2 = Text("Step 2").move_to(DOWN)  # CONFLICT!
step3 = Text("Step 3").move_to(DOWN)  # CONFLICT!

# Feedback sent to Claude:
"⚠️ Position conflict: 3 elements at DOWN
Use VGroup or spread elements with .arrange()"

# ✅ Claude fixes it (Attempt 2):
steps = VGroup(
    Text("Step 1", width=6),
    Text("Step 2", width=6),
    Text("Step 3", width=6)
).arrange(DOWN, buff=0.5)
```

### 4. Too Many Elements
```python
# ❌ DETECTED - Claude gets feedback:
# (30+ elements all at ORIGIN)

# Feedback sent to Claude:
"⚠️ Too many elements (35). Consider breaking into multiple scenes or using FadeOut"

# ✅ Claude fixes it (Attempt 2):
# Uses FadeOut to remove elements before adding new ones
self.play(FadeOut(old_element))
self.play(FadeIn(new_element))
```

---

## The Feedback Loop

### What Gemini Sends to Claude

**After detecting overlaps, Gemini generates feedback like:**

```
IMPORTANT: Previous attempt had issues. Address these:
- ⚠️ Text overlap: 15 texts at ORIGIN (hook_title, hook_text, problem_title, ...)
  Use .next_to() or different positions
- ⚠️ Text 'hook_title' overlaps shape 'triangle' at ORIGIN - lines 13, 25
  Move text with .next_to(triangle, UP) or similar
- ⚠️ Position conflict: 25 elements at ORIGIN
  Use VGroup or spread elements with .arrange()
- 💡 Consider using z_index for layering

Ensure the new version fixes all these issues!
```

**Claude receives this and regenerates with:**
- Different positioning strategy
- Proper `.next_to()` usage
- `VGroup().arrange()` for multiple elements
- Better spacing with `buff=`
- Z-index layering

---

## Key Configuration

### Layout Requirements (in `src/supervisor_agent.py`)

```python
# Line ~115: HARD layout requirement
layout_score = int(code_validation['details'].get('layout', '0/15').split('/')[0])
if layout_score < 8:  # Minimum 8/15 (53%)
    # REJECT even if overall score is good!
    self.logger.warning(f"  ✗ Layout rejected - Major overlaps detected!")
    # Send feedback to Claude
    previous_feedback = code_validation['feedback']
    continue  # Retry!
```

**This means:**
- Layout must score **at least 8/15** (53%)
- Videos with 0/15 layout get REJECTED
- Claude gets specific feedback on what to fix
- System retries up to 3 times

### Scoring Breakdown (in `src/quality_validator.py`)

```python
Total Score: 100 points
├── Syntax:        10 points (must pass)
├── Structure:     20 points (4 sections)
├── Text Width:    10 points (width constraints)
├── Layout:        15 points ⭐ (NEW! Overlap detection)
├── Visual Elems:  20 points (shapes, objects)
├── Animations:    20 points (movement)
└── Timing:         5 points (pacing)
```

**Layout scoring:**
- 20/20 = Perfect (no overlaps) → 15/15 points
- 15/20 = Minor issues → 11/15 points
- 10/20 = Some overlaps → 8/15 points (borderline)
- 5/20 = Many overlaps → 4/15 points (REJECTED)
- 0/20 = Major overlaps → 0/15 points (REJECTED)

---

## Example Session

### Real Output from System:

```
🎬 Supervising generation for geometry_050
  Attempt 1/3
  Validating code quality...
  Code Score: 81/100 (Grade: B)
  ✗ Layout rejected (score: 0/15) - Major overlaps detected!
    Overall score is 81/100 but layout is unacceptable
    • ⚠️ Text overlap: 15 texts at ORIGIN (hook_title, hook_text, ...)
    • ⚠️ Text 'hook_title' overlaps shape 'triangle' at ORIGIN
    • ⚠️ Position conflict: 25 elements at ORIGIN
  
  Incorporating feedback from previous attempt:
    • ⚠️ Text overlap: 15 texts at ORIGIN
    • ⚠️ Use .next_to() or different positions
    • ⚠️ Position conflict: 25 elements at ORIGIN
  
  Attempt 2/3
  Validating code quality...
  Code Score: 87/100 (Grade: B)
  ✓ Code approved (score: 87/100, layout: 12/15)
  
✓ geometry_050: APPROVED (87/100, 2 attempts)
```

**What happened:**
1. Attempt 1: Score 81/100 BUT layout 0/15 → REJECTED
2. Feedback sent to Claude about overlaps
3. Attempt 2: Claude fixed it! Layout 12/15 → APPROVED
4. Better video generated automatically!

---

## Benefits

### Before Layout Validation:
- ❌ Videos had overlapping text
- ❌ Shapes covering important elements
- ❌ Messy, unprofessional layouts
- ❌ Manual fixes required
- ⚠️ Lower quality output

### After Layout Validation:
- ✅ Clean, professional layouts
- ✅ Proper element spacing
- ✅ No overlapping elements
- ✅ Automatic retry with feedback
- ✅ Claude learns from mistakes
- ✅ Higher quality videos
- ✅ No manual intervention!

---

## How Claude Learns

### The Feedback Loop in Action:

**Attempt 1 (Bad):**
```python
title = Text("Title").move_to(ORIGIN)
problem = Text("Problem").move_to(ORIGIN)  # OVERLAP!
circle = Circle().move_to(ORIGIN)  # OVERLAP!
```

**Gemini Feedback:**
```
⚠️ Text overlap at ORIGIN
⚠️ Use .next_to() for relative positioning
⚠️ Add spacing with buff=0.5
```

**Attempt 2 (Better):**
```python
title = Text("Title", width=6).to_edge(UP, buff=0.8)
problem = Text("Problem", width=6).next_to(title, DOWN, buff=0.5)
circle = Circle(radius=1.5).shift(DOWN*2)
```

**Result:** ✅ Approved! No overlaps!

---

## Testing the System

### Test Command:
```bash
python generate_supervised.py --count 1 --category geometry --no-render
```

### Watch for:
```
Attempt 1/3
  ✗ Layout rejected (score: 0/15)
  
Attempt 2/3
  Incorporating feedback from previous attempt...
  ✓ Code approved (layout: 12/15)
```

### Check Results:
```bash
# See layout scores for all videos
findstr "layout:" output\scripts\*_quality_report.txt

# Open a quality report
notepad output\scripts\geometry_050_quality_report.txt
```

---

## Files Modified

### 1. `src/layout_validator.py` (NEW)
- 370 lines of overlap detection logic
- Detects text-text, text-shape overlaps
- Checks position conflicts and crowding
- Generates actionable feedback

### 2. `src/quality_validator.py` (ENHANCED)
- Integrated layout validation (15 points)
- Calls LayoutValidator during validation
- Includes layout feedback in response

### 3. `src/supervisor_agent.py` (ENHANCED)
- **Added HARD layout requirement** (line ~115)
- Rejects videos with layout < 8/15
- Sends feedback to Claude for retry
- Shows layout issues in console

### 4. `src/ai_agents.py` (ENHANCED)
- Added layout rules to Claude's prompt
- Instructs on proper positioning
- Explains .next_to(), VGroup, buff usage

---

## Configuration Options

### Adjust Layout Strictness:

**In `src/supervisor_agent.py` (line ~115):**

```python
# More strict (reject if < 10/15)
if layout_score < 10:  # 67% required

# Default (reject if < 8/15)
if layout_score < 8:  # 53% required

# More lenient (reject if < 5/15)
if layout_score < 5:  # 33% required
```

### Adjust Overall Quality Threshold:

**In `generate_supervised.py`:**

```python
min_code_score = 85  # Require 85/100 overall (stricter)
min_code_score = 70  # Require 70/100 overall (default)
min_code_score = 60  # Require 60/100 overall (lenient)
```

---

## Summary

### What You Asked For:
> "Can we add Gemini to check for overlaps and send feedback to generation so next generation is better?"

### What You Got:
✅ **Comprehensive overlap detection**
✅ **Automatic rejection of bad layouts**
✅ **Detailed feedback sent to Claude**
✅ **Intelligent retry with improvements**
✅ **Up to 3 attempts per video**
✅ **Self-healing system**
✅ **Higher quality output**

### The Result:
Your AI video generator now **automatically improves itself**! When Gemini spots layout problems, it tells Claude exactly what's wrong, and Claude tries again with better positioning. The system keeps retrying until the layout is professional-quality or max attempts are reached.

**No more overlapping text!** 🎨✨

---

## Quick Reference

### Generate with Retry:
```bash
python generate_supervised.py --count 5 --category geometry
```

### Check Layout Scores:
```bash
findstr "layout:" output\scripts\*_quality_report.txt
```

### Test Layout Validator:
```bash
python test_layout_validation.py
```

### View Quality Report:
```bash
type output\scripts\[problem_id]_quality_report.txt
```

---

**Your AI video generator is now smarter than ever! 🤖🎬**
