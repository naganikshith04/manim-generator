# Supervisor Agent - Quick Start Guide

## 🎯 What is the Supervisor?

The Supervisor Agent ensures **every video meets quality standards** before rendering. It:
- Validates code quality (70+ score required)
- Catches errors automatically
- Provides feedback to AI for improvements
- Retries up to 3 times with improvements
- Saves detailed quality reports

## 🚀 How to Generate Videos with Supervision

### Option 1: Quick Test (Recommended First)
```bash
cd manim-generator
python generate_supervised.py --test
```
**What this does:**
- Generates 1 problem
- Validates with supervisor
- Shows quality score
- Saves quality report
- Does NOT render video (fast test)

### Option 2: Generate 1 Video with Rendering
```bash
python generate_supervised.py --count 1
```
**What this does:**
- Generates 1 problem
- Validates with supervisor (retries if needed)
- Renders video if approved
- Saves to `output/videos/`

### Option 3: Batch Generation (5 videos)
```bash
python generate_supervised.py --count 5
```
**What this does:**
- Generates 5 problems
- Each validated independently
- Only approved scripts get rendered
- Detailed statistics at end

### Option 4: Script Generation Only (No Rendering)
```bash
python generate_supervised.py --count 10 --no-render
```
**What this does:**
- Generates 10 scripts
- All validated (70+ score)
- Saves approved scripts
- No video rendering (render later)

## 📊 What You'll See

### During Generation:
```
🎬 SUPERVISED VIDEO GENERATION
============================================================
Requested: 3 videos
Quality baseline: 70/100
Max retry attempts: 3

[1/3] Selecting problems...
  • prob_001: The Monty Hall Problem
  • num_002: Perfect Number Puzzle
  • geo_003: Circle Theorem

[2/3] Generating scripts with quality supervision...

============================================================
Processing: prob_001 - The Monty Hall Problem
============================================================
🎬 Supervising generation for prob_001
  Attempt 1/3
  Validating code quality...
  Code Score: 85/100 (Grade: B)
  ✓ Code approved (score: 85/100)
  Quality report saved: prob_001_quality_report.txt
✓ prob_001: APPROVED (85/100, 1 attempts)

[3/3] Rendering 3 approved videos...
✓ Video saved: prob_001.mp4
```

### Final Summary:
```
SUPERVISED GENERATION SUMMARY
============================================================
Requested:         3 videos
Problems selected: 3
Scripts approved:  3
Videos rendered:   3
Failed:            0
Total attempts:    4
Duration:          145.2 seconds

📊 QUALITY STATISTICS
------------------------------------------------------------
Success rate:      3/3 (100.0%)
Avg quality score: 83.3/100
Avg attempts:      1.3
Grade distribution:
  A: 1 video(s)
  B: 2 video(s)

📝 INDIVIDUAL RESULTS
------------------------------------------------------------
✓ prob_001: Score 85/100 (Grade: B, 1 attempts)
✓ num_002: Score 92/100 (Grade: A, 1 attempts)
✓ geo_003: Score 73/100 (Grade: C, 2 attempts)
```

## 📁 Output Files

### Generated Files:
```
manim-generator/
├── output/
│   ├── scripts/
│   │   ├── prob_001.py                    ← Approved Manim script
│   │   └── prob_001_quality_report.txt    ← Quality details
│   └── videos/
│       └── prob_001.mp4                   ← Rendered video
└── logs/
    └── supervised_20260318_180000.json    ← Complete results
```

### Quality Report Example:
```
============================================================
QUALITY VALIDATION REPORT
============================================================

📝 CODE QUALITY
------------------------------------------------------------
Score: 85/100 (Grade: B)
Status: ✓ APPROVED

Details:
  • syntax: ✓ Valid
  • structure: 20/20
  • text_width: 15/15
  • visual_elements: 5 shapes (25/25)
  • animations: 12 animations (20/20)
  • timing: 4 wait() calls (7/10)

Feedback:
  ⚠ Could add more wait() calls for better pacing
============================================================
```

## 🔄 Comparison: With vs Without Supervisor

### OLD Way (orchestrator.py):
```bash
python src/orchestrator.py --count 5
```
- ❌ No quality validation
- ❌ Errors found during render (wastes time)
- ❌ No automatic retry
- ❌ Manual review needed
- ❌ Inconsistent quality

### NEW Way (with supervisor):
```bash
python generate_supervised.py --count 5
```
- ✅ Every script validated (70+ score)
- ✅ Errors caught before render
- ✅ Automatic retry with feedback
- ✅ No manual review needed
- ✅ Consistent quality guaranteed

## 🎯 Quality Scoring Breakdown

Your scripts are scored on:

| Category | Points | What It Checks |
|----------|--------|----------------|
| **Syntax** | 10 | Must be valid Python |
| **Structure** | 20 | HOOK, PROBLEM, SOLUTION, ANSWER sections |
| **Text Width** | 15 | Prevents text cutoff (width= parameter) |
| **Visual Elements** | 25 | Shapes, diagrams (3+ required) |
| **Animations** | 20 | Create, Transform, Flash, etc. (5+ required) |
| **Timing** | 10 | Proper pacing with wait() calls (4+ required) |
| **TOTAL** | **100** | **Pass: 70+** |

## 📈 Feedback Loop in Action

### Example: Claude Makes a Mistake

**Attempt 1:**
```
Code Score: 0/100 ✗ REJECTED
Error: Syntax error: Line 243: '(' was never closed
```

**Supervisor sends feedback to Claude:**
```
"Fix syntax error on line 243: unclosed parenthesis"
```

**Attempt 2:**
```
Code Score: 85/100 ✓ APPROVED
Claude fixed the error based on feedback!
```

**This happens automatically - you don't do anything!**

## 🛠️ Advanced Usage

### Generate Many Scripts, Render Later
```bash
# Generate 20 validated scripts
python generate_supervised.py --count 20 --no-render

# Render them later (when you have time)
cd output/scripts
manim prob_001.py -pqh
manim prob_002.py -pqh
# ... etc
```

### CI/CD Integration
```yaml
# .github/workflows/daily-videos.yml
- name: Generate supervised videos
  run: |
    cd manim-generator
    python generate_supervised.py --count 10
    
- name: Check quality
  run: |
    # Only passes if 70%+ approved
    python check_quality_metrics.py
```

## 🔍 Troubleshooting

### "No problems available"
- Add more problems to `data/problems.json`
- Or reset used problems: `data/used_problems.json`

### "Code generation failed"
- Check AWS credentials for Bedrock
- Check `GOOGLE_API_KEY` in `.env`
- Review logs in `manim_shorts.log`

### Low quality scores
- Scores below 70 will retry automatically
- After 3 attempts, will fail
- Review quality report for specific feedback

## 📚 Next Steps

1. **Test it**: `python generate_supervised.py --test`
2. **Generate 5 videos**: `python generate_supervised.py --count 5`
3. **Review quality reports** in `output/scripts/`
4. **Check generated videos** in `output/videos/`
5. **Review statistics** in `logs/supervised_*.json`

## 🎉 Benefits

### For You:
- ✅ No bad videos ever published
- ✅ Consistent 70+ quality
- ✅ Time saved (no manual review)
- ✅ Detailed quality tracking

### For Automation:
- ✅ Run daily cron job with confidence
- ✅ Self-healing (auto-retry)
- ✅ Quality metrics tracked
- ✅ Production-ready

## 💡 Tips

1. **Start small**: Test with 1-3 videos first
2. **Review reports**: Read quality reports to understand scoring
3. **Adjust threshold**: Can change 70 to 80 in `generate_supervised.py` if needed
4. **Track metrics**: Review logs to see improvement over time
5. **Use `--no-render`**: For fast script validation without rendering

---

**You now have enterprise-grade quality control!** 🚀

Every video is validated, scored, and only approved scripts get rendered. No more manual review needed!
