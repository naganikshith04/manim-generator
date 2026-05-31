# AI-Powered YouTube Metadata Generation

## 🎯 Overview

Automatically generate YouTube-optimized titles, descriptions, and hashtags using Claude AI instead of using plain database titles.

**Before:** "Square Inside a Circle - Math Short #geo_001"  
**After:** "Can You Solve This in 10 Seconds? 🤔"

---

## ✨ Features

### 1. AI-Generated Titles
- **Catchy and click-worthy** (40-60 characters)
- Uses emotional hooks and curiosity gaps
- Incorporates numbers, questions, or challenges
- Examples:
  - "This Math Trick Will Blow Your Mind!"
  - "Can You Solve This in 10 Seconds?"
  - "99% Get This Wrong!"

### 2. Optimized Descriptions
- **Engaging hook** at the start
- Clear problem explanation
- Solution teaser (not full solution)
- Call-to-action (subscribe, like, comment)
- Professional and educational tone
- 150-200 words optimized for YouTube Shorts

### 3. Smart Hashtags
- Mix of broad and specific tags
- Category-specific hashtags
- Trending educational tags
- Always includes #Shorts for YouTube Shorts algorithm

---

## 🚀 Usage

### Automatic (Default)

AI metadata generation is **enabled by default** when uploading videos:

```bash
# Upload with AI-generated metadata (default)
python upload_all_videos.py

# Upload specific privacy level
python upload_all_videos.py --privacy public
```

### Disable AI Metadata

If you prefer basic titles, use the `--no-ai` flag:

```bash
# Use basic database titles instead
python upload_all_videos.py --no-ai
```

---

## 📁 File Structure

```
src/
├── youtube_metadata_generator.py  # NEW: AI metadata generator
├── youtube_uploader.py            # Updated: Integrates AI metadata
└── ai_agents.py                   # AI model configurations

upload_all_videos.py               # Updated: AI metadata by default
```

---

## 🔧 How It Works

### 1. **YouTubeMetadataGenerator Class**

```python
from src.youtube_metadata_generator import YouTubeMetadataGenerator

generator = YouTubeMetadataGenerator()
metadata = generator.generate_metadata(problem)

# Returns:
# {
#   'title': 'Can You Solve This in 10 Seconds? 🤔',
#   'description': 'Think you're good at geometry? Here's a challenge...',
#   'hashtags': '#Shorts #Math #Geometry #Challenge #Education...'
# }
```

### 2. **Integration with YouTubeUploader**

```python
# AI metadata enabled (default)
uploader = YouTubeUploader(use_ai_metadata=True)

# AI metadata disabled
uploader = YouTubeUploader(use_ai_metadata=False)
```

### 3. **Claude AI Prompt Engineering**

The generator sends:
- Problem title
- Category (geometry, DSA, physics, etc.)
- Hook text
- Problem statement
- Answer preview

And receives:
- Catchy YouTube title
- Engaging description
- Optimized hashtags

---

## 📊 Example Output

### Input (Database)
```json
{
  "id": "geo_001",
  "title": "Square Inside a Circle",
  "category": "geometry",
  "hook": "Ever wondered about shapes fitting inside other shapes?"
}
```

### Output (AI-Generated)
```json
{
  "title": "Can You Solve This in 10 Seconds? 🤔",
  "description": "Think you're good at geometry? Here's a challenge that stumps 90% of people!\n\nTHE PROBLEM: A square with side length 4 is perfectly inscribed inside a circle. Can you calculate the area of the shaded region between the circle and the square?\n\nMost people overthink this, but there's actually an elegant solution using the Pythagorean theorem and basic circle formulas. The diagonal of the square becomes the diameter of the circle - that's your key insight!\n\nThe answer? 8π - 16 ≈ 9.13 square units\n\nDid you get it right? Drop your answer in the comments below! 👇\n\n🔔 SUBSCRIBE for daily math challenges that actually make sense\n💡 LIKE if you solved it (or learned something new)\n💬 COMMENT your solving time...",
  "hashtags": "#Shorts #Math #Geometry #MathChallenge #BrainTeaser #Education #STEM #MathProblem #LearnOnTikTok #MathTricks #Quiz #Puzzle #MathShorts #GeometryChallenge #EdTok"
}
```

---

## 🎨 Category-Specific Optimization

The AI generates different styles based on category:

| Category | Focus |
|----------|-------|
| **Geometry** | Visual problem-solving, spatial reasoning |
| **Algebra** | Pattern recognition, equation solving |
| **DSA** | Algorithm challenges, coding problems |
| **Physics** | Real-world applications, experiments |
| **Chemistry** | Reactions, molecular structures |
| **Logic Puzzles** | Brain teasers, critical thinking |

---

## ⚙️ Configuration

### Model Settings

Currently uses: **Claude 3.5 Sonnet (Bedrock)**
- Model ID: `us.anthropic.claude-sonnet-4-5-20250929-v1:0`
- Region: `us-east-1`
- Temperature: `0.7` (creative but focused)

### Fallback Behavior

If AI generation fails:
- Automatically falls back to basic metadata
- Uses problem title with category label
- Generates standard description template
- No upload interruption

---

## 🔍 Testing

### Test Single Problem

```bash
# Test metadata generation
python src/youtube_metadata_generator.py

# Output saved to: test_metadata.json
```

### View Generated Metadata

```bash
# Check the test output
cat test_metadata.json
```

---

## 📈 Benefits

### 1. **Better Click-Through Rates (CTR)**
- Catchy titles increase video discovery
- Emotional hooks drive engagement
- Question-based titles create curiosity

### 2. **Improved YouTube Algorithm Performance**
- Optimized hashtags for better categorization
- Engaging descriptions increase watch time
- Shorts-specific formatting

### 3. **Consistent Quality**
- AI ensures professional tone
- Category-appropriate language
- Educational yet entertaining style

### 4. **Time Savings**
- No manual title writing needed
- Automatic description generation
- Batch processing supported

---

## 🛠️ Advanced Usage

### Batch Generate Metadata

```python
from src.youtube_metadata_generator import YouTubeMetadataGenerator
import json

generator = YouTubeMetadataGenerator()

# Load problems
with open('data/problems.json', 'r') as f:
    problems = json.load(f)

# Generate for all problems
results = generator.batch_generate(problems[:5])

# Save results
with open('batch_metadata.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
```

### Custom Metadata

```python
# Override AI metadata for specific videos
uploader = YouTubeUploader(use_ai_metadata=False)

# Upload with custom metadata
custom_problem = {
    'id': 'custom_001',
    'title': 'My Custom Title',
    'hook': 'Custom hook text',
    'description': 'Custom description...'
}

uploader.upload_video(video_path, custom_problem)
```

---

## 🚨 Troubleshooting

### Issue: AI generation fails

**Symptom:** Warning message about AI generation failure

**Solution:** 
- Check AWS Bedrock credentials
- Verify model ID is correct
- System automatically uses fallback metadata

### Issue: Encoding errors (emojis)

**Symptom:** UnicodeEncodeError in terminal

**Solution:**
- Already handled: metadata saved to JSON files
- Emojis properly encoded in uploads
- YouTube API handles Unicode correctly

### Issue: Title too long

**Symptom:** Title exceeds 100 characters

**Solution:**
- Automatically truncated to 100 chars
- Claude usually generates 40-60 char titles
- No action needed

---

## 📝 Future Enhancements

- [ ] A/B testing different title styles
- [ ] Analytics integration for CTR tracking
- [ ] Custom prompt templates per category
- [ ] Multi-language support
- [ ] Title sentiment analysis
- [ ] Trending topic integration

---

## 🎓 Best Practices

### 1. **Review Before Publishing**
```bash
# Use dry-run to preview
python upload_all_videos.py --dry-run
```

### 2. **Monitor Performance**
- Track which titles get better CTR
- Adjust prompts based on data
- Test different categories

### 3. **Category Consistency**
- Ensure problem categories are accurate
- Better categories = better AI titles
- Update category_context in generator if needed

---

## 📚 Related Documentation

- [YouTube Upload Guide](YOUTUBE-CHANNEL-SETUP.md)
- [Daily Automation](DAILY-AUTOMATION.md)
- [AI Agents Configuration](src/ai_agents.py)

---

## ✅ Summary

✅ AI-generated titles are catchy and click-worthy  
✅ Descriptions are optimized for YouTube Shorts  
✅ Hashtags improve discoverability  
✅ Enabled by default (use `--no-ai` to disable)  
✅ Automatic fallback if AI fails  
✅ Works with all problem categories  

**Result:** Your videos will have professional, engaging metadata that maximizes views and engagement! 🚀
