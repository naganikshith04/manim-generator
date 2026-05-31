# Documentation Index

**Manim Shorts Generator** - Complete documentation hub

---

## 📚 Quick Navigation

### 🚀 Getting Started
- **[Quick Start Guide](../QUICK-START.md)** - Get running in 5 minutes
- **[Setup Guide](guides/setup.md)** - Detailed installation (coming soon)
- **[Main README](../README.md)** - Project overview

### ✨ Features
- **[AI Metadata Generation](features/ai-metadata.md)** - YouTube-optimized titles/descriptions
- **[Daily Rotation System](features/daily-rotation.md)** - 5 videos per day (3 rotating + 2 DSA)
- **[Parallel Processing](features/parallel-processing.md)** - Fast batch generation
- **[Layout Validation](features/layout-validation.md)** - Quality assurance

### 📖 Guides
- **[Daily Workflow](guides/daily-workflow.md)** - Your daily routine
- **[Problem Generation](guides/problem-generation.md)** - Bulk problem creation (coming soon)
- **[YouTube Upload](guides/youtube-upload.md)** - Publishing videos (coming soon)

### 📋 Reference
- **[Commands Reference](reference/commands.md)** - All CLI commands
- **[API Reference](reference/api.md)** - Code documentation (coming soon)
- **[Configuration](reference/configuration.md)** - Settings guide (coming soon)

### 🔧 Development
- **[Trending Research](development/trending-research.md)** - Viral content analysis (270+ problems)
- **[DSA Integration](development/dsa-integration.md)** - Algorithm problems setup
- **[Changelog](development/changelog.md)** - Feature updates

---

## 🎯 Common Tasks

### Daily Production
```bash
# Generate 5 videos (3 rotating + 2 DSA)
python daily_batch_all_categories.py

# Upload with AI metadata
python upload_all_videos.py --privacy public
```

### Problem Management
```bash
# Generate trending problems
python scripts/bulk_problem_generator.py

# Check problem database status
python -c "import json; data=json.load(open('data/problems.json')); print(f'Total: {len(data)} problems')"
```

### Testing
```bash
# Test AI metadata generation
python src/youtube_metadata_generator.py

# Generate single video
python generate_supervised.py
```

---

## 📊 System Overview

### Architecture
```
Input (Problems DB) 
    ↓
AI Agents (Script, Narration, Layout)
    ↓
Manim Renderer (Animation)
    ↓
Voice Generator (TTS)
    ↓
Video Compositor (Final MP4)
    ↓
YouTube Uploader (AI Metadata)
```

### Key Components
- **AI Agents**: Claude-powered content generation
- **Manim**: Mathematical animation engine
- **TTS**: Edge TTS for narration
- **YouTube API**: Automated uploads

---

## 🔥 Features at a Glance

| Feature | Status | Description |
|---------|--------|-------------|
| AI Titles | ✅ | Catchy, viral-optimized |
| Trending Hashtags | ✅ | #Viral #FYP #ForYou |
| Daily Rotation | ✅ | 5 videos (3+2 strategy) |
| Retry Logic | ✅ | 3 attempts per video |
| Guarantee | ✅ | Always get 5 videos |
| Bulk Generator | ✅ | 100 problems/category |
| Parallel Processing | ✅ | Multi-worker generation |
| Quality Validation | ✅ | Layout/timing checks |

---

## 📈 Problem Database

**Current Status**: 173/900 problems (19%)

| Category | Count | Target | Priority |
|----------|-------|--------|----------|
| Algebra | 2 | 100 | URGENT |
| Physics | 8 | 100 | URGENT |
| Geometry | 47 | 100 | Low |
| DSA | 30 | 100 | Medium |
| Probability | 24 | 100 | Medium |
| Number Theory | 24 | 100 | Medium |
| Chemistry | 15 | 100 | High |
| Logic Puzzles | 12 | 100 | High |
| Combinatorics | 11 | 100 | High |

**Goal**: 100 problems per category (900 total)

---

## 🆘 Need Help?

### Documentation Issues
- **Missing guide?** Check [Development section](#-development)
- **Broken link?** Report via issue tracker
- **Want to contribute?** See contributing guide (coming soon)

### Common Problems
1. **Videos fail to generate**: Check logs in `logs/` directory
2. **Upload errors**: Verify `client_secrets.json` exists
3. **AI errors**: Check AWS Bedrock credentials

### Support
- **Issues**: Use GitHub issue tracker
- **Discussions**: GitHub Discussions
- **Documentation**: This site!

---

## 📝 Documentation Standards

### Writing Guidelines
- Clear, concise language
- Code examples for all features
- Screenshots when helpful
- Keep updated with code changes

### File Organization
```
docs/
├── features/      # What the system can do
├── guides/        # How to accomplish tasks
├── reference/     # Technical details
└── development/   # For contributors
```

---

## 🔄 Recent Updates

**Latest Changes** (May 31, 2026):
- ✅ Reorganized all documentation
- ✅ Added AI metadata generation
- ✅ Implemented daily rotation (5 videos)
- ✅ Created bulk problem generator
- ✅ Added trending research (270+ problems)

**See**: [Complete Changelog](development/changelog.md)

---

## 🎓 Learning Path

### Beginner
1. Read [Quick Start Guide](../QUICK-START.md)
2. Follow [Daily Workflow](guides/daily-workflow.md)
3. Review [Commands Reference](reference/commands.md)

### Intermediate
1. Explore [Features Documentation](features/)
2. Learn [Problem Generation](guides/problem-generation.md)
3. Study [Trending Research](development/trending-research.md)

### Advanced
1. Read [Architecture Guide](development/architecture.md)
2. Review [API Reference](reference/api.md)
3. Contribute to development

---

**Last Updated**: May 31, 2026, 11:30 PM SGT  
**Documentation Version**: 2.0
