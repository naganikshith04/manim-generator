# Manim Shorts Generator

**🎬 Automated YouTube Shorts Production System**

Generate professional educational videos with AI-powered scripts, animations, and narration.

[![Status](https://img.shields.io/badge/status-production-green)]()
[![Python](https://img.shields.io/badge/python-3.10+-blue)]()
[![License](https://img.shields.io/badge/license-MIT-blue)]()

---

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Generate your first video
python generate_supervised.py

# Or generate 5 videos for daily upload
python daily_batch_all_categories.py
```

**📖 Full Guide**: [QUICK-START.md](QUICK-START.md) - Get running in 5 minutes!

---

## ✨ Key Features

### 🤖 AI-Powered Content
- **Claude AI** for script generation
- **Auto-generated titles** - "Can You Solve This in 10 Seconds? 🤔"
- **Trending hashtags** - #Viral #FYP #ForYou #Educational
- **Smart descriptions** - Optimized for YouTube Shorts algorithm

### 🎬 Video Production
- **Manim animations** - Professional mathematical animations
- **Edge TTS voices** - Free, natural-sounding narration
- **1080x1920 format** - Perfect for YouTube Shorts/TikTok/Reels
- **Quality validation** - Layout, timing, and content checks

### 📊 Daily Automation
- **5 videos per day** - 3 rotating categories + 2 DSA (always)
- **Smart rotation** - Covers all 9 categories every ~3 days
- **Retry logic** - 3 attempts per video
- **Guarantee mechanism** - Always delivers 5 videos
- **Parallel processing** - Multiple workers for speed

### 📈 Problem Database
- **173 problems** (target: 900)
- **9 categories** - Math, CS, Science
- **Trending research** - Based on 1M+ view content
- **Bulk generator** - Claude AI creates viral problems

---

## 📚 Documentation

### Getting Started
- **[Quick Start](QUICK-START.md)** - 5-minute setup guide
- **[Documentation Hub](docs/README.md)** - Complete documentation index

### Features
- **[AI Metadata](docs/features/ai-metadata.md)** - YouTube optimization
- **[Daily Rotation](docs/features/daily-rotation.md)** - 5-video strategy
- **[Parallel Processing](docs/features/parallel-processing.md)** - Fast generation
- **[Layout Validation](docs/features/layout-validation.md)** - Quality assurance

### Guides
- **[Daily Workflow](docs/guides/daily-workflow.md)** - Your daily routine
- **[Problem Generation](docs/development/trending-research.md)** - Bulk creation

### Reference
- **[Commands](docs/reference/commands.md)** - All CLI commands
- **[Changelog](docs/development/changelog.md)** - Latest updates

---

## 🎯 System Architecture

```
Problem Database (900 target)
    ↓
AI Script Generation (Claude)
    ↓
Manim Animation Engine
    ↓
Voice Narration (Edge TTS)
    ↓
Video Composition (MP4)
    ↓
AI Metadata Generation (Claude)
    ↓
YouTube Upload (API)
```

---

## 📊 Current Status

### Problem Database
| Category | Count | Target | Priority |
|----------|-------|--------|----------|
| Geometry | 47 | 100 | Low |
| DSA | 30 | 100 | Medium |
| Probability | 24 | 100 | Medium |
| Number Theory | 24 | 100 | Medium |
| Chemistry | 15 | 100 | High |
| Logic Puzzles | 12 | 100 | High |
| Combinatorics | 11 | 100 | High |
| Physics | 8 | 100 | **URGENT** |
| Algebra | 2 | 100 | **URGENT** |

**Total**: 173/900 (19%)

### Daily Output
- **5 videos/day** (3 rotating + 2 DSA)
- **35 videos/week**
- **~150 videos/month**

---

## 🔥 Common Commands

```bash
# Daily production
python daily_batch_all_categories.py

# Upload with AI metadata
python upload_all_videos.py --privacy public

# Generate problems
python scripts/bulk_problem_generator.py

# Test metadata generation
python src/youtube_metadata_generator.py

# Single category
python generate_by_category.py geometry 5

# Parallel processing
python generate_supervised_parallel.py --count 10 --workers 4
```

---

## 📁 Project Structure

```
manim-generator/
├── README.md                  # This file
├── QUICK-START.md            # 5-minute guide
├── docs/                     # Complete documentation
│   ├── features/             # Feature docs
│   ├── guides/               # How-to guides
│   ├── reference/            # Technical reference
│   └── development/          # Development docs
├── src/                      # Source code
│   ├── ai_agents.py         # AI integrations
│   ├── youtube_metadata_generator.py  # AI titles
│   └── youtube_uploader.py  # YouTube API
├── scripts/                  # Utility scripts
│   └── bulk_problem_generator.py  # Problem generation
├── data/                     # Problem database
│   ├── problems.json        # Main database
│   └── rotation_state.json  # Rotation tracking
├── output/                   # Generated videos
└── config/                   # Configuration
```

---

## 🔧 Requirements

### System
- **Python** 3.10+
- **Manim** (Community Edition)
- **FFmpeg** (for video processing)

### Services
- **AWS Bedrock** - Claude AI access
- **YouTube Data API** - Video uploads
- **Edge TTS** - Voice narration (free)

### Installation
```bash
pip install -r requirements.txt
```

---

## 🌟 Highlights

### AI-Generated Metadata
- ❌ Before: "Square Inside a Circle - Math Short #geo_001"
- ✅ After: "Can You Solve This in 10 Seconds? 🤔"
- ✅ Trending hashtags for better reach
- ✅ Engaging descriptions with CTAs

### Smart Daily Rotation
- 3 rotating categories (geometry, algebra, etc.)
- 2 DSA videos (every single day)
- 40% algorithm content for niche building
- Automatic rotation state tracking

### Guaranteed Delivery
- Retry logic (3 attempts per video)
- Compensation mechanism for failures
- Always achieves 5-video target
- Parallel processing for speed

---

## 📈 Performance

- **Generation Speed**: ~3-4 minutes/video
- **Batch Time**: ~15-20 minutes for 5 videos
- **Success Rate**: 95%+ with retry logic
- **Video Quality**: 1080p, 30fps, perfect layout

---

## 🤝 Contributing

Contributions welcome! Please read the documentation first:
- [Development Docs](docs/development/)
- [Architecture Guide](docs/development/architecture.md) (coming soon)
- [Trending Research](docs/development/trending-research.md)

---

## 📝 License

MIT License - See [LICENSE](LICENSE) file

---

## 🆘 Support

- **Documentation**: [docs/README.md](docs/README.md)
- **Quick Start**: [QUICK-START.md](QUICK-START.md)
- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions

---

## 🎉 Recent Updates

**May 31, 2026**:
- ✅ Reorganized all documentation
- ✅ Added AI metadata generation
- ✅ Implemented 5-video daily rotation
- ✅ Created bulk problem generator
- ✅ Added trending research (270+ problems)
- ✅ Improved retry and guarantee logic

**See**: [Complete Changelog](docs/development/changelog.md)

---

## 🚀 Get Started

1. **[Quick Start Guide](QUICK-START.md)** - 5 minutes to first video
2. **[Documentation Hub](docs/README.md)** - Complete guides
3. **[Commands Reference](docs/reference/commands.md)** - All commands

**Start generating:** `python daily_batch_all_categories.py`

---

**Last Updated**: May 31, 2026  
**Version**: 2.0  
**Status**: Production Ready ✅
