# Adding New Categories

## Quick Start

**Add a new category in 4 steps:**

1. Add problems to `data/problems.json` with new category name
2. (Optional) Create category-specific visual templates
3. Generate videos: `python generate_by_category.py --category NEW_CATEGORY --count 5`
4. Done! Videos auto-generate with narration.

---

## What is a Category?

Categories organize problems by subject area:

**Current categories:**
- `geometry` - Shapes, areas, angles
- `probability` - Chance, statistics
- `algebra` - Equations, variables
- `physics` - Motion, forces, energy
- `chemistry` - Atoms, molecules, reactions
- `number_theory` - Primes, divisibility
- `combinatorics` - Counting, permutations
- `logic_puzzles` - Deduction, reasoning

**Potential new categories:**
- `calculus` - Derivatives, integrals
- `trigonometry` - Sine, cosine, triangles
- `statistics` - Data analysis, graphs
- `computer_science` - Algorithms, complexity
- `biology` - Cells, genetics, evolution
- `economics` - Supply, demand, markets
- `astronomy` - Stars, planets, space

---

## Method 1: Simple Category (Recommended)

Just add problems with the new category name. The system handles the rest automatically!

### 1. Add Problems

Add to `data/problems.json`:

```json
{
  "id": "calculus_001",
  "category": "calculus",
  "title": "Derivative of x²",
  "problem_statement": "Find the derivative of f(x) = x²",
  "solution_steps": [
    "Use power rule: d/dx(xⁿ) = n·xⁿ⁻¹",
    "Apply with n = 2",
    "Result: 2·x²⁻¹ = 2x"
  ],
  "answer": "f'(x) = 2x"
},
{
  "id": "calculus_002",
  "category": "calculus",
  "title": "Area Under a Curve",
  "problem_statement": "Find the area under y = x from 0 to 2",
  "solution_steps": [
    "Set up integral: ∫₀² x dx",
    "Integrate: [x²/2]₀²",
    "Evaluate: (4/2) - (0/2) = 2"
  ],
  "answer": "2 square units"
}
```

### 2. Generate Videos

```bash
python generate_by_category.py --category calculus --count 2
```

**That's it!** Videos are auto-generated with:
- Edge TTS narration
- Standard visual layout
- Automatic timing

---

## Method 2: Custom Category Template (Advanced)

Create specialized visuals for your category.

### 1. Create Category Template

**File:** `templates/category_calculus.py`

```python
"""
Custom template for Calculus videos
"""
from manim import *
from manim_voiceover import VoiceoverScene
from src.edge_tts_service import EdgeTTSService

config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920

class CalculusTemplate(VoiceoverScene):
    """Template optimized for calculus problems"""
    
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        # Your problem data (injected during generation)
        problem = self.get_problem_data()
        
        # Hook
        with self.voiceover(text=problem['hook']) as tracker:
            title = Text(problem['title'], 
                        font_size=48, color=YELLOW, weight=BOLD)
            title.to_edge(UP, buff=1.5)
            self.play(Write(title))
        
        self.play(FadeOut(title))
        
        # Problem with function graph
        with self.voiceover(text=problem['problem_statement']) as tracker:
            # Create axes for calculus visualization
            axes = Axes(
                x_range=[-3, 3, 1],
                y_range=[-2, 8, 1],
                x_length=6,
                y_length=8,
                axis_config={"color": BLUE}
            )
            axes.scale(0.5).to_edge(DOWN)
            
            # Plot function (example: x²)
            graph = axes.plot(lambda x: x**2, color=GREEN)
            
            self.play(Create(axes), Create(graph))
        
        # Solution with derivative visualization
        with self.voiceover(text=" ".join(problem['solution_steps'])) as tracker:
            # Show tangent line, area, etc.
            # (Add your calculus-specific visuals)
            pass
        
        # Answer
        with self.voiceover(text=f"The answer is: {problem['answer']}") as tracker:
            answer = MathTex(problem['answer'], font_size=48, color=YELLOW)
            answer.move_to(ORIGIN)
            self.play(FadeIn(answer, scale=1.3))
        
        self.play(*[FadeOut(mob) for mob in self.mobjects])
    
    def get_problem_data(self):
        # Injected during generation
        return getattr(self, '_problem_data', {})
```

### 2. Create Generator Script

**File:** `generate_calculus.py`

```python
"""
Generate calculus videos using custom template
"""
import json
import subprocess
from pathlib import Path

def generate_calculus_videos(count=5):
    with open('data/problems.json') as f:
        problems = json.load(f)
    
    calculus_problems = [p for p in problems if p['category'] == 'calculus'][:count]
    
    for problem in calculus_problems:
        # Use custom template
        script = create_from_template(problem, 'templates/category_calculus.py')
        
        # Save and render
        script_file = f"generated_{problem['id']}.py"
        with open(script_file, 'w') as f:
            f.write(script)
        
        # Render
        subprocess.run(f"python -m manim -ql {script_file}", shell=True)

def create_from_template(problem, template_path):
    # Load template and inject problem data
    with open(template_path) as f:
        template = f.read()
    
    # Inject problem data
    script = template.replace(
        "def get_problem_data(self):",
        f"def get_problem_data(self):\n        return {json.dumps(problem, indent=8)}"
    )
    
    return script

if __name__ == "__main__":
    generate_calculus_videos(count=5)
```

### 3. Generate

```bash
python generate_calculus.py
```

---

## Category Naming Guidelines

### Good Category Names

✅ **Descriptive and specific:**
- `calculus` (not `math2`)
- `organic_chemistry` (not `chem_advanced`)
- `data_structures` (not `cs_part2`)

✅ **Lowercase with underscores:**
- `machine_learning` (not `MachineLearning`)
- `linear_algebra` (not `linear-algebra`)

✅ **Concise but clear:**
- `trig` or `trigonometry` (both OK)
- `stats` or `statistics` (both OK)

### Category Structure

Categories should have:
- **Focus**: Clear subject boundary
- **Depth**: At least 5-10 problems
- **Variety**: Different problem types
- **Progression**: Easy → Medium → Hard

---

## Category Examples

### Example 1: Trigonometry

```json
{
  "id": "trig_001",
  "category": "trigonometry",
  "title": "Sine Wave Basics",
  "hook": "What's the maximum value of sin(x)?",
  "problem_statement": "Find the maximum and minimum values of f(x) = sin(x)",
  "solution_steps": [
    "Sin(x) oscillates between -1 and 1",
    "Maximum occurs at x = π/2 + 2πn",
    "Minimum occurs at x = -π/2 + 2πn"
  ],
  "answer": "Max: 1, Min: -1"
}
```

### Example 2: Computer Science

```json
{
  "id": "cs_001",
  "category": "computer_science",
  "title": "Binary Search Efficiency",
  "hook": "How many steps to find an element in 1 million items?",
  "problem_statement": "Using binary search on a sorted list of 1,000,000 items, what's the maximum number of comparisons needed?",
  "solution_steps": [
    "Binary search divides the list in half each step",
    "Maximum steps = log₂(n)",
    "log₂(1,000,000) ≈ 20"
  ],
  "answer": "Only 20 comparisons!"
}
```

### Example 3: Biology

```json
{
  "id": "bio_001",
  "category": "biology",
  "title": "Cell Division Math",
  "hook": "One cell becomes how many after 10 divisions?",
  "problem_statement": "A cell divides into 2 cells every hour. After 10 hours, how many cells are there?",
  "solution_steps": [
    "Each division doubles the count",
    "After n divisions: 2ⁿ cells",
    "After 10 divisions: 2¹⁰ = 1,024"
  ],
  "answer": "1,024 cells"
}
```

---

## Testing Your Category

```bash
# 1. Check problems exist
python3 -c "
import json
problems = json.load(open('data/problems.json'))
category_problems = [p for p in problems if p.get('category') == 'YOUR_CATEGORY']
print(f'Found {len(category_problems)} problems')
for p in category_problems[:5]:
    print(f\"  - {p['id']}: {p['title']}\")
"

# 2. Generate test video
python generate_by_category.py --category YOUR_CATEGORY --count 1

# 3. Verify output
ls media/videos/generated_*/1920p15/*.mp4
```

---

## Category Best Practices

### Content Guidelines

**Good category:**
- 10+ problems
- Variety of difficulty levels
- Visual opportunities (graphs, diagrams, animations)
- Clear progression
- Engaging hooks

**Consider splitting if:**
- Category has 50+ problems
- Two distinct sub-topics
- Different visual styles needed

**Consider merging if:**
- Category has <5 problems
- Overlaps heavily with another category
- Limited variety

### Visual Considerations

Each category should have:
- **Color scheme** - Consistent across category
- **Key visuals** - Standard representations (e.g., graphs for calculus)
- **Transitions** - Smooth flow between sections

**Example color schemes:**
- Calculus: Blue/Green (analytical)
- Chemistry: Red/Yellow (reactive)
- Biology: Green/Brown (organic)
- Physics: Purple/Orange (dynamic)

---

## Migrating Problems to New Category

If you want to reorganize:

```bash
# 1. Backup first
cp data/problems.json data/problems.json.backup

# 2. Edit in Python
python3 << 'EOF'
import json

with open('data/problems.json') as f:
    problems = json.load(f)

# Update category for specific problems
for p in problems:
    if p['id'] in ['geo_050', 'geo_051', 'geo_052']:
        p['category'] = 'solid_geometry'  # New category

with open('data/problems.json', 'w') as f:
    json.dump(problems, f, indent=2)

print("Updated problems")
EOF

# 3. Verify
python3 -c "import json; json.load(open('data/problems.json'))"
```

---

## Quick Category Checklist

Before finalizing a new category:

- [ ] 5+ problems added to `data/problems.json`
- [ ] Category name is lowercase with underscores
- [ ] Each problem has required fields (id, category, title, problem_statement, answer)
- [ ] Solution steps are clear and concise
- [ ] Test generation works: `python generate_by_category.py --category NEW_CATEGORY --count 1`
- [ ] Videos have audio narration
- [ ] Visual style is appropriate for the subject

---

## See Also

- **ADD_PROBLEMS.md** - Adding individual problems
- **VIDEO_GENERATION_RULES.md** - Video best practices
- **COMMANDS.md** - Generation commands
- **data/problems.json** - Problem database
