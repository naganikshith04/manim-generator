"""
Shorts/Reels-Optimized Prompt Generator

For viral short-form content:
- Hook in 3 seconds
- Visual-first (minimal text)
- Surprise/counterintuitive
- Fast-paced
- Clear payoff
"""

class ShortsPromptGenerator:
    """Generate prompts optimized for shorts/reels viral potential"""
    
    @staticmethod
    def build_shorts_prompt(problem: dict, target_duration: float = 60.0) -> str:
        """
        Build a prompt optimized for TikTok/Instagram Reels/YouTube Shorts
        
        Key principles:
        - Hook in first 3 seconds (visual surprise)
        - Fast pace (no dead time)
        - Visual-heavy (less text, more shapes/animations)
        - Counterintuitive reveal
        - Clear "wow" moment
        """
        
        category_hooks = {
            'geometry': 'VISUAL PARADOX or OPTICAL ILLUSION',
            'probability': 'COUNTERINTUITIVE RESULT (bet you can\'t guess!)',
            'algebra': 'QUICK TRICK or PATTERN',
            'physics': 'SURPRISING PHENOMENON',
            'number_theory': 'MIND-BLOWING PATTERN',
            'combinatorics': 'IMPOSSIBLE SEEMING COUNT'
        }
        
        category = problem.get('category', 'math')
        hook_type = category_hooks.get(category, 'SURPRISING FACT')
        
        prompt = f"""Generate a VIRAL SHORT-FORM Manim script for TikTok/Instagram Reels/YouTube Shorts.

🎯 TARGET: 60-SECOND ATTENTION-GRABBING CONTENT

PROBLEM:
- ID: {problem['id']}
- Title: {problem['title']}
- Category: {problem['category']}
- Problem: {problem['problem_statement']}
- Solution: {', '.join(problem.get('solution_steps', []))}
- Answer: {problem['answer']}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔥 SHORTS/REELS FORMULA (CRITICAL!)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⏱️ SECTION 1: HOOK (0-3s) - GRAB ATTENTION INSTANTLY!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
GOAL: Stop the scroll! Visual surprise in first frame.

FORBIDDEN:
❌ "Here's an interesting problem..."
❌ Long title cards
❌ Text-heavy intro
❌ Slow fade-ins

REQUIRED:
✅ INSTANT visual impact (shape appears immediately)
✅ Movement in first 0.5s
✅ Bright colors (YELLOW, CYAN, PURPLE)
✅ Question text: MAX 6 WORDS, font_size=60+
✅ Zero dead time

HOOK TYPES BY CATEGORY:
- {category}: {hook_type}

EXAMPLE (Geometry):
```python
# INSTANT IMPACT - no slow intro!
paradox_shape = <eye-catching shape>
paradox_shape.scale(2)  # BIG!
self.add(paradox_shape)  # Appear instantly, no animation
self.play(Rotate(paradox_shape, PI), run_time=0.8)
hook_text = Text("Wait... WHAT?!", font_size=70, color=YELLOW, weight=BOLD)
self.play(Write(hook_text, run_time=0.5))
self.wait(1.7)  # Total: 3s
```

⏱️ SECTION 2: PROBLEM (3-18s) - VISUAL SETUP
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
GOAL: Show the puzzle VISUALLY, not with text.

FORBIDDEN:
❌ Long text explanations
❌ Paragraphs of problem statement
❌ Static diagrams
❌ Boring title: "The Problem"

REQUIRED:
✅ SHOW the puzzle with shapes/animations
✅ Text: MAX 10 words per screen
✅ 2-3 text cards MAX (each ≤1s on screen)
✅ Constant motion (shapes transforming, moving)
✅ Question builds curiosity: "Can you spot it?" "What happens?"

VISUAL PRIORITY:
- 80% shapes/animations
- 20% text (labels only)

EXAMPLE:
```python
# SHOW, don't tell
shape1 = Circle(radius=1, color=BLUE)
shape2 = Square(side_length=2, color=RED)
self.play(Create(shape1), Create(shape2), run_time=1)
question = Text("Which is bigger?", font_size=50)
self.play(FadeIn(question, run_time=0.5))
self.play(shape1.animate.scale(1.5), run_time=1)
# Visual surprise: they're equal!
self.wait(1)  # Let viewer think
```

⏱️ SECTION 3: SOLUTION (18-53s) - FAST VISUAL REVEAL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
GOAL: Build to "AHA!" moment with rapid visual steps.

FORBIDDEN:
❌ Step-by-step text explanations
❌ "First we do X, then we do Y..."
❌ Walls of text
❌ Slow pacing

REQUIRED:
✅ 3-4 VISUAL steps (not text steps!)
✅ Each step = transformation/animation (0.5-1s each)
✅ Minimal text: "Watch this..." "Now this..." "Almost there..."
✅ Use arrows, highlights, color changes
✅ Build anticipation with each step
✅ NO PAUSES longer than 1.5s

PACING:
- Step 1: 1.5s (quick transformation)
- Step 2: 2s (key insight)
- Step 3: 1.5s (setup for reveal)
- Transition animations: 0.5s each
- Brief waits for impact: 1s max

EXAMPLE:
```python
# FAST visual steps
step1 = Text("Watch...", font_size=40)
self.play(FadeIn(step1, run_time=0.3))
self.play(Transform(shape1, shape2, run_time=1))  # Visual step 1
self.play(FadeOut(step1, run_time=0.2))

step2 = Text("Now this...", font_size=40)
self.play(FadeIn(step2, run_time=0.3))
self.play(Rotate(shape2, PI, run_time=1))  # Visual step 2
# etc - KEEP MOVING
```

⏱️ SECTION 4: PAYOFF (53-60s) - MIND BLOWN!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
GOAL: Satisfying reveal + memorable takeaway.

FORBIDDEN:
❌ Long final answer text
❌ Boring conclusion
❌ "So the answer is..."

REQUIRED:
✅ VISUAL reveal (shape transformation, explosion, highlight)
✅ Answer: MAX 8 WORDS, HUGE text (font_size=70+)
✅ Flash/explosion effect
✅ Optional: "Follow for more!" (if space)
✅ End on high energy

EXAMPLE:
```python
# BIG REVEAL
answer_shape = <final form>
self.play(
    Transform(current_shape, answer_shape),
    Flash(answer_shape, color=GOLD),
    run_time=1.5
)
answer_text = Text("THEY'RE EQUAL!", font_size=80, color=GOLD, weight=BOLD)
self.play(Write(answer_text, run_time=1))
self.play(
    answer_shape.animate.scale(1.5),
    answer_text.animate.set_color(YELLOW),
    run_time=1
)
self.wait(1.5)
```

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚡ SHORTS STYLE RULES (NON-NEGOTIABLE)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. ZERO DEAD TIME
   - No wait() > 2s EVER
   - Always something moving
   - Fast transitions (run_time=0.5-1s)

2. TEXT MINIMALISM
   - MAX 10 words per text object
   - Font size 40+ (readable on mobile)
   - On screen < 3s
   - HIGH CONTRAST colors

3. VISUAL PRIORITY
   - Show with shapes, not text
   - Constant motion
   - Color changes, transformations
   - Use entire vertical frame

4. ENERGY LEVEL: HIGH
   - Fast animations
   - Bright colors
   - Flash effects for emphasis
   - No slow fades

5. MOBILE-FIRST
   - Vertical format (1080x1920) ✓
   - Large elements
   - High contrast
   - Readable at small size

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎨 VISUAL STYLE GUIDE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

COLORS (High contrast, punchy):
- Primary: YELLOW, CYAN, PURPLE, PINK
- Accent: GOLD, ORANGE, GREEN
- Avoid: Dull colors, grays
- Background: Dark (#1a1a1a) for contrast

SHAPES (Bold and clear):
- Large scale (fill frame)
- Thick strokes (stroke_width=5-8)
- Fill opacity 0.3-0.6 (see-through)
- Rounded corners preferred

TEXT:
- font_size: 40-80 (huge!)
- width: 6-7 (mobile-safe)
- weight=BOLD for emphasis
- Colors: YELLOW, CYAN, WHITE

ANIMATIONS (Fast and snappy):
- Create: 0.5-1s
- Transform: 0.8-1.2s
- Rotate: 0.5-1s
- Write: 0.3-0.8s
- NO slow fades (>1.5s)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📱 TECHNICAL REQUIREMENTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

```python
from manim import *

config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920

class MathShort_{problem['id']}(Scene):
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # Your viral short content here!
        # Remember: FAST, VISUAL, SURPRISING!
```

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 VIRAL POTENTIAL CHECKLIST
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Must have ALL of these:
✅ Hook grabs attention in <3s
✅ Visual surprise (not predictable)
✅ Keeps moving (no dead time)
✅ Clear "wow" moment
✅ Rewatchable (make sense on 2nd view)
✅ Ends on high energy
✅ Mobile-friendly visuals

Bonus (for extra virality):
✅ Counterintuitive result
✅ "Wait, what?!" moment
✅ Satisfying visual transformation
✅ Pattern that clicks suddenly

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

NOW GENERATE THE SCRIPT!

Focus on:
1. INSTANT visual hook (first 3s)
2. SHOW the problem (shapes, not text)
3. FAST visual solution (transformations)
4. BIG satisfying reveal

Make it VIRAL! 🔥
"""
        
        return prompt
    
    @staticmethod
    def build_shorts_narration_prompt(problem: dict) -> str:
        """Generate narration prompt for shorts/reels"""
        
        return f"""Generate SHORT, PUNCHY narration for a 60-second viral short.

PROBLEM: {problem['title']}

NARRATION STYLE:
- Fast-paced (180 words/minute, not 150)
- Conversational ("Check this out!" not "Let us examine...")
- Exciting tone (use "Wait...", "But here's the thing...", "Mind blown!")
- Short sentences (5-8 words each)
- Questions to viewer ("Can you spot it?" "What do you think?")
- Build suspense ("But wait...", "Here's where it gets crazy...")
- Clear payoff ("BOOM! That's why!")

STRUCTURE:
Hook (3s): "Wait... WHAT?! [Surprising statement]"
Problem (15s): "Look at this. [Brief setup]. Can you figure it out?"
Solution (35s): "Watch this... Now this... Almost there... YES!"
Payoff (7s): "MIND. BLOWN. [Key insight in 5 words]"

FORBIDDEN:
❌ "Hello everyone..."
❌ "In this video..."
❌ "Let's solve step by step..."
❌ Academic tone
❌ Long explanations

REQUIRED:
✅ Energy and excitement
✅ Direct address ("You probably think...")
✅ Build anticipation
✅ Clear "aha!" moment
✅ Memorable one-liner ending

Generate narration that makes people go "WHOA!" and share it!
"""

# Test
if __name__ == "__main__":
    test_problem = {
        'id': 'test_001',
        'title': 'The Circle Square Paradox',
        'category': 'geometry',
        'problem_statement': 'Can a circle and square have the same perimeter AND area?',
        'solution_steps': ['Compare formulas', 'Find the relationship', 'Discover the impossible'],
        'answer': 'No! It\'s mathematically impossible.'
    }
    
    generator = ShortsPromptGenerator()
    prompt = generator.build_shorts_prompt(test_problem, 60.0)
    
    print("="*60)
    print("SHORTS-OPTIMIZED PROMPT")
    print("="*60)
    print(prompt[:2000])  # First 2000 chars
    print("\n...")
