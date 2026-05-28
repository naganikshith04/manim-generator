# Problem Standards & Curation Guide

## 🎯 What Makes a Good YouTube Shorts Problem?

### Core Criteria (Must Have All):
1. ✅ **"Aha!" Moment** - Surprising or counterintuitive result
2. ✅ **Visual Appeal** - Can be illustrated with shapes/diagrams
3. ✅ **Short Solution** - Explainable in 60 seconds or less
4. ✅ **Broad Appeal** - Understandable without advanced math
5. ✅ **Memorable** - Viewers will want to share it

### YouTube Shorts Optimization:
- **Duration**: Problem + solution fits in 45-60 seconds
- **Complexity**: High school level or below
- **Hook**: First 3 seconds must grab attention
- **Visual**: Must have minimum 3 visual elements
- **Payoff**: Clear, satisfying conclusion

## 📊 Problem Quality Scoring (0-100)

### Category Scores:

#### 1. Visual Potential (25 points)
- **25**: Can show transformations, animations, geometric proofs
- **20**: Has clear diagrams but limited animation
- **15**: Mostly text with some simple shapes
- **10**: Primarily algebraic manipulation
- **5**: Pure text problem

#### 2. "Wow" Factor (25 points)
- **25**: Mind-blowing, counterintuitive result (Monty Hall level)
- **20**: Surprising result that makes you think
- **15**: Clever trick or pattern
- **10**: Interesting but expected
- **5**: Standard textbook problem

#### 3. Accessibility (20 points)
- **20**: Anyone can understand (no prerequisites)
- **15**: Requires basic arithmetic only
- **10**: Needs algebra or basic geometry
- **5**: Requires advanced math concepts

#### 4. Brevity (15 points)
- **15**: Full explanation in 45 seconds
- **10**: Needs 60 seconds
- **5**: Needs 90+ seconds
- **0**: Too complex for shorts format

#### 5. Shareability (15 points)
- **15**: "You have to see this!" viral potential
- **10**: "That's cool" worth sharing
- **5**: "Interesting" may share
- **0**: Unlikely to share

### Minimum Score: 70/100 to approve

## 🔍 Where to Source Problems

### High-Quality Sources:

#### 1. **Math Competition Sites** (Excellent)
- **Art of Problem Solving (AOPS)** - https://artofproblemsolving.com
  - AMC 8/10/12 problems
  - MATHCOUNTS
  - Filter: geometry, counting, number theory
- **Project Euler** - First 50 problems (visual ones)
- **Math Olympiad** - Problems with geometric proofs

#### 2. **Educational YouTube Channels** (Great Ideas)
- **3Blue1Brown** - Analyze video topics
- **Numberphile** - Problem descriptions
- **Stand-up Maths** - Recreational math
- **Mathologer** - Visual proofs

#### 3. **Books** (Classic Problems)
- "Mathematical Puzzles" by Peter Winkler
- "The Colossal Book of Mathematics" by Martin Gardner
- "Aha! Insight" by Martin Gardner
- "Which Way Did the Bicycle Go?" by MAA

#### 4. **Websites** (Curated Collections)
- **Math StackExchange** - Highly voted questions
- **Brilliant.org** - Problem of the week
- **Cut-the-Knot** - Interactive mathematics
- **NRICH** - Cambridge University problems

#### 5. **Reddit** (Community Favorites)
- r/math - "Beautiful problems" threads
- r/learnmath - Popular visual problems
- r/mathriddles - Shareable puzzles

### What to Avoid:
- ❌ Problems requiring calculators
- ❌ Heavily computational problems
- ❌ Abstract algebra/analysis
- ❌ Problems with lengthy setup
- ❌ Non-visual pure logic

## 🤖 Automated Scraping Strategy

### Approach 1: Web Scraping (Semi-Automated)
```python
# Scrape from public sources
sources = [
    "Project Euler (first 50)",
    "AOPS Alcumus (free problems)",
    "Cut-the-Knot problem archive",
    "NRICH problem library"
]

# Filter criteria
filters = {
    "difficulty": "easy to medium",
    "visual_potential": "high",
    "solution_length": "short",
    "tags": ["geometry", "number_theory", "combinatorics"]
}
```

### Approach 2: AI Generation (Fully Automated)
```python
# Use Claude to generate problems
prompt = """
Generate 10 math problems perfect for 60-second animated videos:
- Must have surprising "aha!" moment
- Must be highly visual (shapes, patterns)
- Solution in 45 seconds or less
- High school level or below
- Include problem statement, solution, and why it's interesting
"""
```

### Approach 3: Hybrid (Best)
1. Scrape classic problems from sources
2. Use AI to enhance/adapt them for video format
3. Validate quality with scoring system
4. Human review of top-scoring problems

## 📝 Problem Format Standard

Each problem must include:

```json
{
  "id": "prob_003",
  "title": "The Calendar Cube Puzzle",
  "category": "combinatorics",
  "difficulty": "medium",
  "visual_score": 25,
  "wow_factor": 20,
  "accessibility": 18,
  "brevity": 15,
  "shareability": 14,
  "total_score": 92,
  
  "problem_statement": "You have two dice that display dates (1-31). What numbers must be on each die?",
  
  "hook": "This puzzle stumps even math professors!",
  
  "solution_outline": [
    "Need to display all dates 01-31",
    "Key insight: 0, 1, 2 must be on both dice",
    "Smart arrangement allows all combinations",
    "6 can double as 9 when flipped!"
  ],
  
  "visual_elements": [
    "Two dice/cubes",
    "Numbers appearing on faces",
    "Rotation animations",
    "Flip transformation"
  ],
  
  "why_interesting": "Combines constraints, counting, and a clever trick",
  
  "tags": ["counting", "constraints", "clever_trick"],
  
  "estimated_duration": 50,
  
  "source": "Classic puzzle",
  "source_url": "https://example.com/calendar-puzzle"
}
```

## ✅ Quality Checklist Before Approval

### Must Pass All:
- [ ] Can explain in 60 seconds or less
- [ ] Has at least 3 visual elements
- [ ] Result is surprising or elegant
- [ ] No advanced math required
- [ ] Has a clear "aha!" moment
- [ ] Can create engaging hook (first 3 sec)
- [ ] Total score ≥ 70/100

### Bonus Points:
- [ ] Has real-world application
- [ ] Relates to famous mathematician
- [ ] Historical context/story
- [ ] Multiple solution approaches
- [ ] Connects to deeper concept

## 🎬 YouTube Shorts Best Practices

### Problem Types That Work Well:
1. **Geometric Puzzles** - Visual transformations
2. **Number Patterns** - Surprising sequences
3. **Probability Paradoxes** - Counterintuitive results
4. **Counting Problems** - With visual proofs
5. **Algebraic Tricks** - With geometric meaning

### Problem Types to Avoid:
1. Pure calculation
2. Abstract concepts
3. Lengthy proofs
4. Multiple cases
5. Requires memorization

### Hook Examples (First 3 Seconds):
- "This problem broke the internet!"
- "99% of people get this wrong!"
- "The answer will surprise you!"
- "Can you solve this before the reveal?"
- "This simple puzzle has an elegant solution"

## 🔄 Content Pipeline

### Stage 1: Collection (100+ problems)
- Scrape/source from quality resources
- AI-generated problems
- Community submissions

### Stage 2: Scoring (Auto + Manual)
- Automated scoring (50+ points)
- AI evaluation (GPT-4)
- Human review (top 30%)

### Stage 3: Approval (50+ problems)
- Score ≥ 70/100
- Passed quality checklist
- Diverse categories
- Ready for production

### Stage 4: Enhancement
- Add engaging hook
- Optimize for 60 seconds
- Plan visual elements
- Write narration script

### Stage 5: Production Queue
- Prioritize by score
- Balance categories
- Schedule generation
- Track performance

## 📈 Performance Tracking

### Metrics to Track:
- Views (target: 10K+ per video)
- Watch time % (target: 80%+)
- Shares (target: 2%+)
- Comments (engagement indicator)
- Likes ratio (target: 95%+)

### Iterate Based on Data:
- Which categories perform best?
- What difficulty level gets most engagement?
- Which visual styles work?
- Hook effectiveness
- Optimal video length

## 🎯 Example: High-Quality Problem

### The Monty Hall Problem
- **Visual Score**: 25/25 (doors, cars, goats)
- **Wow Factor**: 25/25 (counterintuitive!)
- **Accessibility**: 20/20 (no math needed)
- **Brevity**: 15/15 (45 seconds)
- **Shareability**: 15/15 (viral classic)
- **Total**: 100/100 ⭐

### Why It's Perfect:
1. ✅ Strong visual (3 doors)
2. ✅ Counterintuitive result
3. ✅ Quick explanation
4. ✅ Famous problem
5. ✅ Endless debate in comments

## 🚀 Scaling Strategy

### Month 1: 30 problems
- Curate 10 classics
- Generate 20 with AI
- Manual review all
- Learn what works

### Month 2: 100 problems
- Automate scoring
- AI pre-filtering
- Review top 30%
- Establish standards

### Month 3: 300+ problems
- Full automation
- AI curation + scoring
- Spot-check only
- Focus on performance

### Long Term: Infinite Content
- Community submissions
- AI generation pipeline
- Performance-based curation
- Multi-domain expansion

## 💡 Pro Tips

1. **Start with classics** - They're proven engaging
2. **Prioritize visual** - This is video content
3. **Test hooks** - A/B test different intros
4. **Watch competitors** - See what works
5. **Iterate rapidly** - Data beats intuition
6. **Build library** - Always have 50+ queued
7. **Diverse categories** - Don't over-index on one type

---

**Remember**: The goal is not just "good problems" but "problems perfect for 60-second animated videos on YouTube Shorts!"

Your target: Problems that make viewers say "Whoa!" and hit share. 🎯
