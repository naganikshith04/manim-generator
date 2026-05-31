# Daily Rotation Strategy - 5 Videos Per Day

**Updated:** May 31, 2026  
**Strategy:** 3 Rotating + 2 DSA = 5 Videos Daily

---

## 🎯 New Strategy

### Daily Video Generation
- **3 videos** from rotating categories (1 each)
- **2 videos** from DSA (always)
- **Total: 5 videos per day**

---

## 🔄 Category Rotation

### Rotation Pool (8 Categories)
1. Geometry
2. Algebra
3. Probability
4. Number Theory
5. Logic Puzzles
6. Combinatorics
7. Chemistry
8. Physics

### DSA (Always Included)
- **2 videos every day**
- Not part of rotation
- Consistent algorithm content

---

## 📅 Example Weekly Schedule

| Day | Rotation (3 videos) | DSA | Total |
|-----|-------------------|-----|-------|
| Mon | Geometry, Algebra, Probability | 2 | 5 |
| Tue | Number Theory, Logic, Combinatorics | 2 | 5 |
| Wed | Chemistry, Physics, Geometry | 2 | 5 |
| Thu | Algebra, Probability, Number Theory | 2 | 5 |
| Fri | Logic, Combinatorics, Chemistry | 2 | 5 |
| Sat | Physics, Geometry, Algebra | 2 | 5 |
| Sun | Probability, Number Theory, Logic | 2 | 5 |

**Note:** Rotation wraps around continuously - every 8 categories get covered in ~2.7 days

---

## 🚀 Usage

### Generate Daily Videos
```bash
python daily_batch_all_categories.py
```

**What happens:**
1. Shows today's category selection
2. Generates 3 rotation videos (1 each)
3. Generates 2 DSA videos
4. Offers to upload to YouTube

**Example output:**
```
Today's Selection:
  Rotation: geometry, algebra, probability (1 video each)
  Always: dsa (2 videos)
  Total: 5 videos
```

---

## 🎨 Rotation State

### Automatic Tracking
- Rotation state saved to: `data/rotation_state.json`
- Automatically advances each day
- Wraps around after all 8 categories

### Manual Reset (if needed)
```bash
# Delete rotation state to start from beginning
del data\rotation_state.json
```

---

## 📊 Benefits

### 1. **DSA Priority**
- 40% of daily content is DSA (2/5 videos)
- Builds algorithm-focused audience
- Consistent computer science content

### 2. **Category Diversity**
- All 8 categories covered every ~3 days
- Fresh content variety
- Appeals to different audiences

### 3. **Manageable Workload**
- Only 5 videos per day
- Easier to maintain quality
- More sustainable long-term

### 4. **Algorithm-Friendly**
- Consistent upload schedule
- Regular DSA content for niche building
- Variety keeps channel dynamic

---

## 🔧 Configuration

Edit `daily_batch_all_categories.py` to customize:

```python
# Number of rotating videos
ROTATION_COUNT = 3  # Change to 2, 4, etc.

# Number of DSA videos
DSA_COUNT = 2  # Change to 1, 3, etc.

# Total daily = ROTATION_COUNT + DSA_COUNT
```

---

## 📈 Content Distribution

### Weekly Breakdown
- **Rotation videos:** 21 per week (3/day × 7 days)
- **DSA videos:** 14 per week (2/day × 7 days)
- **Total:** 35 videos per week

### Monthly Breakdown
- **Rotation videos:** ~90 per month
- **DSA videos:** ~60 per month
- **Total:** ~150 videos per month

---

## 🎯 Hashtag Strategy

### Trending Hashtags (NEW)
AI-generated hashtags now include:
- `#Viral`
- `#Trending`
- `#FYP` (For You Page)
- `#ForYou`
- `#Educational`

### NO Problem IDs
- ❌ Removed: `Problem ID: geo_001`
- ✅ Added: Trending platform hashtags
- Better for YouTube Shorts algorithm

---

## 💡 Why This Strategy?

### 1. **DSA Focus**
Computer science/algorithm content is:
- High value for viewers
- Good for career-focused audience
- Less saturated than general math

### 2. **Rotation Balance**
- Every category gets coverage
- No category neglected
- Builds diverse subscriber base

### 3. **Consistency**
- Predictable upload pattern
- YouTube algorithm rewards consistency
- Easier to maintain long-term

---

## 🛠️ Troubleshooting

### Check Current Rotation
```bash
# View rotation state
python -c "import json; print(json.load(open('data/rotation_state.json')))"
```

### Skip to Specific Categories
```bash
# Manually edit rotation_state.json
# Set "current_index" to desired position (0-7)
```

### Generate Specific Categories
```bash
# Override automatic rotation
python generate_by_category.py geometry 1
python generate_by_category.py dsa 2
```

---

## 📚 Related Commands

```bash
# Daily generation (automatic rotation)
python daily_batch_all_categories.py

# Upload generated videos
python upload_all_videos.py --privacy public

# Test metadata generation
python src/youtube_metadata_generator.py

# Generate specific category
python generate_by_category.py [category] [count]
```

---

## ✅ Summary

| Feature | Value |
|---------|-------|
| Daily Videos | 5 |
| Rotation Videos | 3 |
| DSA Videos | 2 (always) |
| Weekly Total | 35 |
| Monthly Total | ~150 |
| DSA Percentage | 40% |
| Rotation Categories | 8 |
| Full Rotation | ~2.7 days |

---

## 🎉 Result

✅ **Consistent DSA content** for algorithm audience  
✅ **Diverse rotation** covers all categories  
✅ **Manageable workload** - only 5 videos/day  
✅ **Trending hashtags** for better reach  
✅ **Automatic rotation** - set it and forget it  

**Just run:** `python daily_batch_all_categories.py` every day! 🚀

---

**Last Updated:** May 31, 2026, 10:52 PM SGT
