# Adding New Problems

## Quick Start

**Add a new problem in 3 steps:**

1. Add problem JSON to `data/problems.json`
2. Generate video: `python generate_by_category.py --category YOUR_CATEGORY --count 1`
3. Done! Video has auto-generated narration.

---

## Problem Structure

### Minimal Problem

```json
{
  "id": "geometry_099",
  "category": "geometry",
  "title": "Your Problem Title",
  "hook": "Engaging opening question?",
  "problem_statement": "The actual problem description.",
  "solution_steps": [
    "Step 1 explanation",
    "Step 2 explanation",
    "Step 3 explanation"
  ],
  "answer": "The final answer"
}
```

### Complete Problem (Recommended)

```json
{
  "id": "geometry_099",
  "category": "geometry",
  "difficulty": "medium",
  "title": "Triangle Area Shortcut",
  "hook": "Can you find the area in 10 seconds?",
  "problem_statement": "A triangle with sides 3, 4, and 5. Find its area without using the standard formula.",
  "visual_description": "Show a right triangle with labeled sides. Highlight the area region.",
  "solution_steps": [
    "Recognize this is a 3-4-5 right triangle",
    "Use the property: area = (leg1 × leg2) / 2",
    "Calculate: (3 × 4) / 2 = 6"
  ],
  "answer": "6 square units",
  "narration_script": "Here's a clever shortcut. A 3-4-5 triangle is special - it's always a right triangle. That means we can use the simple formula: half the product of the legs. Three times four is twelve, divided by two gives us six square units!",
  "tags": ["geometry", "triangle", "pythagorean", "area"]
}
```

---

## Field Reference

### Required Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `id` | string | Unique identifier | `"geometry_099"` |
| `category` | string | Problem category | `"geometry"` |
| `title` | string | Short title | `"Triangle Area Shortcut"` |
| `problem_statement` | string | The actual problem | `"A triangle with sides..."` |
| `answer` | string | Final answer | `"6 square units"` |

### Recommended Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `hook` | string | Engaging opening | `"Can you solve this in 10 seconds?"` |
| `solution_steps` | array | Step-by-step solution | `["Step 1...", "Step 2..."]` |
| `visual_description` | string | What to show visually | `"Show a right triangle..."` |
| `difficulty` | string | easy/medium/hard | `"medium"` |

### Optional Fields

| Field | Type | Description |
|-------|------|-------------|
| `tags` | array | Searchable tags |
| `narration_script` | string | Custom narration (overrides auto-gen) |
| `related_problems` | array | IDs of related problems |
| `source` | string | Where the problem came from |

---

## Step-by-Step Guide

### 1. Choose an ID

**Format:** `{category}_{number}`

```json
"id": "geometry_099"
"id": "algebra_042"
"id": "physics_015"
```

**Check existing IDs:**
```bash
cat data/problems.json | grep '"id"' | sort
```

### 2. Pick a Category

Available categories:
- `geometry`
- `probability`
- `algebra`
- `physics`
- `chemistry`
- `number_theory`
- `combinatorics`
- `logic_puzzles`

(See ADD_CATEGORIES.md to create new categories)

### 3. Write the Problem

**Good problem statement:**
- Clear and concise
- Includes all necessary information
- Engaging and visual

**Example:**
```json
"problem_statement": "A square with side length 4 is inscribed in a circle. What is the area between them?"
```

### 4. Add Solution Steps

**Guidelines:**
- 3-5 steps max (for 60-second videos)
- Each step should be clear and short
- Build logically from one to the next

**Example:**
```json
"solution_steps": [
  "Find the diagonal: d = 4√2",
  "This diagonal is the circle's diameter",
  "Circle area: π(2√2)² = 8π",
  "Square area: 4² = 16",
  "Difference: 8π - 16 ≈ 9.13"
]
```

### 5. Add to Database

1. **Open** `data/problems.json`
2. **Find** the end of the category section
3. **Add** your problem (don't forget the comma!)
4. **Validate** JSON:
   ```bash
   python3 -c "import json; json.load(open('data/problems.json'))"
   ```

### 6. Generate Video

```bash
# Single video
python generate_by_category.py --category geometry --count 1

# Or use the template manually
cp VIDEO_TEMPLATE.py geometry_099.py
# Edit geometry_099.py with your problem data
python -m manim -ql geometry_099.py Geometry099
```

---

## Examples

### Example 1: Geometry Problem

```json
{
  "id": "geo_050",
  "category": "geometry",
  "difficulty": "easy",
  "title": "Circle Area Doubling",
  "hook": "What happens when you double a circle's radius?",
  "problem_statement": "If you double a circle's radius, what happens to its area?",
  "visual_description": "Show two circles - one with radius r, one with radius 2r. Compare areas.",
  "solution_steps": [
    "Original area: A₁ = πr²",
    "Doubled radius: r₂ = 2r",
    "New area: A₂ = π(2r)² = 4πr²",
    "Comparison: A₂ = 4 × A₁"
  ],
  "answer": "The area quadruples (becomes 4 times larger)",
  "tags": ["geometry", "circle", "area", "scaling"]
}
```

### Example 2: Probability Problem

```json
{
  "id": "prob_020",
  "category": "probability",
  "difficulty": "medium",
  "title": "Birthday Paradox Lite",
  "hook": "How many people needed for a 50% chance of shared birthdays?",
  "problem_statement": "In a group of random people, how many are needed for a 50% probability that two share a birthday?",
  "solution_steps": [
    "Opposite probability: no shared birthdays",
    "For n people: P(no match) = (365/365) × (364/365) × ... × ((365-n+1)/365)",
    "Calculate for increasing n",
    "At n=23: P(no match) ≈ 0.493",
    "Therefore: P(match) ≈ 0.507 > 50%"
  ],
  "answer": "Only 23 people!",
  "tags": ["probability", "birthday paradox", "counterintuitive"]
}
```

### Example 3: Simple Chemistry

```json
{
  "id": "chem_010",
  "category": "chemistry",
  "difficulty": "easy",
  "title": "Water's Hidden Atoms",
  "hook": "How many atoms in one water molecule?",
  "problem_statement": "Water has the formula H₂O. How many total atoms are in one molecule?",
  "solution_steps": [
    "H₂ means 2 hydrogen atoms",
    "O means 1 oxygen atom",
    "Total: 2 + 1 = 3 atoms"
  ],
  "answer": "3 atoms (2 hydrogen + 1 oxygen)",
  "tags": ["chemistry", "molecules", "basic"]
}
```

---

## Narration Tips

### Auto-Generated Narration

By default, narration is created from:
1. `hook` → Opening
2. `problem_statement` → Problem description
3. `solution_steps` → Solution walkthrough
4. `answer` → Final answer reveal

### Custom Narration

Override with `narration_script`:

```json
{
  "narration_script": "Here's a fascinating puzzle. Imagine a square perfectly inscribed in a circle. The square has side length 4. What's the area between them? Here's the trick: the diagonal of the square equals the circle's diameter. Using the Pythagorean theorem, that's 4 root 2. So the circle's area is 8 pi. The square's area is 16. Subtract them, and you get 8 pi minus 16, which is about 9.13 square units!"
}
```

**Narration Guidelines:**
- Keep it conversational
- Use simple language
- Aim for 30-60 seconds when read aloud
- Include pauses/transitions ("First...", "Next...", "Finally...")

---

## Testing Your Problem

```bash
# 1. Validate JSON
python3 -c "import json; json.load(open('data/problems.json'))"

# 2. Generate video
python generate_by_category.py --category YOUR_CATEGORY --count 1

# 3. Check output
ls media/videos/generated_*/1920p15/*.mp4
```

---

## Common Mistakes

### ❌ Missing Comma
```json
{
  "id": "geo_001",
  "title": "Problem 1"
}  // Missing comma!
{
  "id": "geo_002",
```

✅ **Fix:** Add comma after closing brace:
```json
{
  "id": "geo_001",
  "title": "Problem 1"
},  // ✅ Correct
{
  "id": "geo_002",
```

### ❌ Duplicate ID
```json
{ "id": "geo_001", ... },
{ "id": "geo_001", ... }  // Duplicate!
```

✅ **Fix:** Use unique IDs:
```bash
# Check for duplicates
cat data/problems.json | grep '"id"' | sort | uniq -d
```

### ❌ Wrong Category
```json
{
  "id": "geo_001",
  "category": "geometery"  // Typo!
}
```

✅ **Fix:** Use exact category names (see list above)

### ❌ Too Long
```json
"problem_statement": "A very very very long problem statement that goes on and on for many sentences and includes lots of unnecessary detail that will make the video too long..."
```

✅ **Fix:** Keep it concise (aim for 2-3 sentences max):
```json
"problem_statement": "A square with side 4 is inscribed in a circle. Find the area between them."
```

---

## Quick Problem Template

Copy this to get started:

```json
{
  "id": "CATEGORY_###",
  "category": "CATEGORY",
  "difficulty": "medium",
  "title": "Your Title Here",
  "hook": "Engaging question?",
  "problem_statement": "Clear problem description.",
  "visual_description": "What to show visually.",
  "solution_steps": [
    "Step 1",
    "Step 2",
    "Step 3"
  ],
  "answer": "The answer",
  "tags": ["tag1", "tag2"]
}
```

---

## See Also

- **ADD_CATEGORIES.md** - Creating new categories
- **PROBLEM-STANDARDS.md** - Quality guidelines (archived)
- **VIDEO_GENERATION_RULES.md** - Video best practices
- **COMMANDS.md** - Generation commands
