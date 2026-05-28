# Documentation Index

**Last Updated:** May 27, 2026

---

## 🚀 Start Here

New to the project? Read these in order:

1. **README.md** - Project overview and quick start
2. **COMMANDS.md** - All available commands
3. **VIDEO_TEMPLATE.py** - Template for creating videos

---

## 📖 Core Documentation

### Creating Content

| Document | Purpose | When to Use |
|----------|---------|-------------|
| **VIDEO_GENERATION_RULES.md** | Best practices for videos | Creating any video |
| **ADD_PROBLEMS.md** | How to add new problems | Adding to database |
| **ADD_CATEGORIES.md** | How to create categories | New subject area |
| **generate_by_category.py** | Batch generation script | Generating multiple videos |

### Migration & Updates

| Document | Purpose | When to Use |
|----------|---------|-------------|
| **MIGRATION_GUIDE.md** | Updating old code | Converting old scripts |
| **CHANGELOG.md** | What changed | Understanding updates |

### Technical Details

| Document | Purpose | When to Use |
|----------|---------|-------------|
| **AUDIO-SYNC-GUIDE.md** | Audio sync technical details | Deep dive into audio |
| **RESEARCH_AUDIO_SYNC.md** | Community research findings | Understanding approach |

---

## 📁 Archived Documentation

Old docs (before May 27, 2026) are in `docs/archive/`:

- `DAILY-AUTOMATION-SETUP.md`
- `ENABLE-VIDEO-RENDERING.md`
- `FREE-SETUP-GUIDE.md`
- `HOSTING-GUIDE.md`
- `SETUP-COMPLETE.md`
- `SETUP-GUIDE.md`
- `TASK-SCHEDULER-SETUP.md`
- `VIRAL_SHORTS_QUICKSTART.md`
- `COMPLETE_SOLUTION_SUMMARY.md`
- `DIAGNOSIS_geometry_038.md`
- `QUICK_FIX.md`
- `SHORTS_PROBLEM_STANDARDS.md`
- `SOLUTION_SUMMARY.md`
- `SYNC_APPROACHES_COMPARISON.md`
- `CO-SYNC-QUICKSTART.md`
- `AUDIO_SYNC_SOLUTIONS.md`

**⚠️ These are outdated** - refer to current docs above.

---

## 🎯 Quick Task Guide

### "I want to..."

**...create my first video**
1. Read README.md
2. Copy VIDEO_TEMPLATE.py
3. Follow COMMANDS.md

**...add a new math problem**
1. Read ADD_PROBLEMS.md
2. Edit data/problems.json
3. Run `python generate_by_category.py --category math --count 1`

**...create a new category (e.g., calculus)**
1. Read ADD_CATEGORIES.md
2. Add problems to data/problems.json with new category
3. Run `python generate_by_category.py --category calculus --count 5`

**...update an old script**
1. Read MIGRATION_GUIDE.md
2. Change `Scene` to `VoiceoverScene`
3. Add EdgeTTSService setup

**...understand audio sync**
1. Read AUDIO-SYNC-GUIDE.md
2. Check VIDEO_GENERATION_RULES.md
3. See working examples (generate_geo_001.py)

**...batch generate videos**
1. Read COMMANDS.md (category section)
2. Run `python generate_by_category.py --category CATEGORY --count N`

**...customize voice**
1. Edit your script
2. Change `EdgeTTSService(voice='female_us')` to another voice
3. Options: male_us, female_uk, male_uk, female_au, male_au

---

## 📊 Documentation Status

| Document | Status | Date |
|----------|--------|------|
| README.md | ✅ Current | May 27, 2026 |
| COMMANDS.md | ✅ Current | May 27, 2026 |
| VIDEO_GENERATION_RULES.md | ✅ Current | May 27, 2026 |
| ADD_PROBLEMS.md | ✅ Current | May 27, 2026 |
| ADD_CATEGORIES.md | ✅ Current | May 27, 2026 |
| MIGRATION_GUIDE.md | ✅ Current | May 27, 2026 |
| CHANGELOG.md | ✅ Current | May 27, 2026 |
| AUDIO-SYNC-GUIDE.md | ✅ Current | May 27, 2026 |
| VIDEO_TEMPLATE.py | ✅ Current | May 27, 2026 |
| generate_by_category.py | ✅ Current | May 27, 2026 |
| docs/archive/* | ⚠️ Archived | Before May 27, 2026 |

---

## 🔍 Finding Information

### By Topic

**Audio/Narration:**
- AUDIO-SYNC-GUIDE.md - Technical details
- VIDEO_GENERATION_RULES.md - Best practices
- EdgeTTSService - src/edge_tts_service.py

**Video Generation:**
- COMMANDS.md - All commands
- VIDEO_TEMPLATE.py - Starting template
- generate_by_category.py - Batch generation

**Content Creation:**
- ADD_PROBLEMS.md - Adding problems
- ADD_CATEGORIES.md - New categories
- data/problems.json - Problem database

**Migration:**
- MIGRATION_GUIDE.md - Updating code
- CHANGELOG.md - What changed

### By File Type

**Markdown (.md):**
- Documentation and guides
- Start with README.md

**Python (.py):**
- VIDEO_TEMPLATE.py - Copy this for new videos
- generate_by_category.py - Batch generation
- src/edge_tts_service.py - Audio service

**JSON:**
- data/problems.json - Problem database
- config/*.json - Configuration files

---

## 📞 Getting Help

1. **Check this index** - Find the right doc
2. **Read the doc** - Most answers are there
3. **Try the example** - Working code in VIDEO_TEMPLATE.py
4. **Check archived docs** - Only if current docs don't help

---

## 🔄 Keeping Docs Updated

When you add features:

1. Update relevant current docs
2. Add new docs if needed
3. Update this index
4. Move outdated docs to archive
5. Update CHANGELOG.md

**Document naming:**
- Use UPPERCASE for important docs
- Use descriptive names (ADD_PROBLEMS not HOWTO)
- Use .md extension for markdown
- Use underscores for multiple words

---

**Questions?** Start with README.md and COMMANDS.md - they cover 90% of use cases!
