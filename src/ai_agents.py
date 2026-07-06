"""
AI Agents module for dynamic content generation
Supports multiple AI models for different tasks
"""
import os
from pathlib import Path
from typing import Dict, Optional
import sys
sys.path.append(str(Path(__file__).parent.parent))

from config import settings

# Import AI libraries
try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

try:
    import boto3
    BEDROCK_AVAILABLE = True
except ImportError:
    BEDROCK_AVAILABLE = False

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

try:
    import together
    TOGETHER_AVAILABLE = True
except ImportError:
    TOGETHER_AVAILABLE = False


class AIAgent:
    """Base class for AI agents"""
    
    def __init__(self, model_name: str):
        self.model_name = model_name
    
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate content from prompt"""
        raise NotImplementedError


class ClaudeAgent(AIAgent):
    """Claude AI agent via Anthropic API"""
    
    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022"):
        super().__init__(model_name)
        
        if not ANTHROPIC_AVAILABLE:
            raise ImportError("Anthropic library not installed: pip install anthropic")
        
        if not settings.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY not found in .env")
        
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    
    def generate(self, prompt: str, max_tokens: int = 4000, temperature: float = 0.7) -> str:
        """Generate content using Claude"""
        try:
            message = self.client.messages.create(
                model=self.model_name,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[{"role": "user", "content": prompt}]
            )
            return message.content[0].text
        except Exception as e:
            print(f"Claude generation error: {e}")
            return None


class ClaudeBedrockAgent(AIAgent):
    """Claude AI agent via AWS Bedrock"""
    
    def __init__(self, model_name: str = None):
        # Use configured model ID or default
        if model_name is None:
            model_name = getattr(settings, 'BEDROCK_MODEL_ID', 'us.anthropic.claude-sonnet-4-5-20250929-v1:0')
        super().__init__(model_name)
        
        if not BEDROCK_AVAILABLE:
            raise ImportError("Boto3 library not installed: pip install boto3")
        
        self.client = boto3.client(
            service_name='bedrock-runtime',
            region_name=settings.AWS_REGION if hasattr(settings, 'AWS_REGION') else 'us-east-1'
        )
    
    def generate(self, prompt: str, max_tokens: int = 4000, temperature: float = 0.7) -> str:
        """Generate content using Claude via Bedrock"""
        try:
            import json
            
            body = json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": [{"role": "user", "content": prompt}]
            })
            
            response = self.client.invoke_model(
                modelId=self.model_name,
                body=body
            )
            
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
        except Exception as e:
            print(f"Bedrock generation error: {e}")
            return None


class GeminiAgent(AIAgent):
    """Gemini AI agent via Google AI API"""
    
    def __init__(self, model_name: str = "gemini-3-flash-preview"):
        super().__init__(model_name)
        
        if not GEMINI_AVAILABLE:
            raise ImportError("Google Generative AI library not installed: pip install google-generativeai")
        
        if not hasattr(settings, 'GOOGLE_API_KEY') or not settings.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY not found in .env")
        
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel(model_name)
    
    def generate(self, prompt: str, max_tokens: int = 4000, temperature: float = 0.7) -> str:
        """Generate content using Gemini"""
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    max_output_tokens=max_tokens,
                    temperature=temperature,
                )
            )
            return response.text
        except Exception as e:
            print(f"Gemini generation error: {e}")
            return None


class TogetherAgent(AIAgent):
    """Together AI agent"""
    
    def __init__(self, model_name: str = "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo"):
        super().__init__(model_name)
        
        if not TOGETHER_AVAILABLE:
            raise ImportError("Together library not installed: pip install together")
        
        if not hasattr(settings, 'TOGETHER_API_KEY') or not settings.TOGETHER_API_KEY:
            raise ValueError("TOGETHER_API_KEY not found in .env")
        
        self.client = together.Together(api_key=settings.TOGETHER_API_KEY)
    
    def generate(self, prompt: str, max_tokens: int = 4000, temperature: float = 0.7) -> str:
        """Generate content using Together AI"""
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Together AI generation error: {e}")
            return None


class ManimCodeGenerator:
    """Generate Manim animation code using AI"""
    
    def __init__(self, agent_type: str = "claude_bedrock"):
        """
        Initialize Manim code generator
        
        Args:
            agent_type: "claude", "claude_bedrock", "gemini", or "together"
        """
        self.agent_type = agent_type
        
        if agent_type == "claude":
            self.agent = ClaudeAgent()
        elif agent_type == "claude_bedrock":
            self.agent = ClaudeBedrockAgent()
        elif agent_type == "gemini":
            self.agent = GeminiAgent()
        elif agent_type == "together":
            self.agent = TogetherAgent()
        else:
            raise ValueError(f"Unknown agent type: {agent_type}")
    
    def generate_manim_script(self, problem: Dict, audio_file: Path, include_audio: bool = True, timing_instructions: str = None) -> str:
        """Generate Manim animation script for a problem
        
        Args:
            problem: Problem dictionary
            audio_file: Path to audio file
            include_audio: Whether to include audio
            timing_instructions: Optional precise timing instructions from audio analysis
        """
        
        audio_instruction = f'4. Add audio: self.add_sound("{audio_file}")' if include_audio else '4. DO NOT include audio (self.add_sound) - voice is disabled'
        
        # Inject timing instructions if provided (from Whisper audio analysis)
        timing_section = ""
        if timing_instructions:
            timing_section = f"""

{'='*80}
AUDIO TIMING SYNCHRONIZATION (CRITICAL!)
{'='*80}

{timing_instructions}

WARNING: YOUR ANIMATIONS MUST MATCH THESE EXACT DURATIONS!
WARNING: Use self.wait() to fill remaining time in each section.
WARNING: Total video duration = total audio duration (shown above)

{'='*80}
"""
        else:
            timing_section = "\n\nSTRICT TIMING STRUCTURE (Total 45-60 seconds):"
        
        # Detect category type for specialized instructions
        category = problem.get('category', '').lower()
        is_dsa = category in ['dsa', 'data structures', 'algorithms']
        is_chemistry = category == 'chemistry'
        is_physics = category == 'physics'
        
        category_specific = ""
        if is_dsa:
            category_specific = """
🖥️ DSA-SPECIFIC VISUALIZATION REQUIREMENTS:

For Data Structures & Algorithms, you MUST create visual representations:

ARRAY/LIST VISUALIZATION:
- Use Rectangle() objects to create array cells
- Group with VGroup: cells = VGroup(*[Rectangle(width=1, height=0.8) for _ in range(n)])
- Arrange: cells.arrange(RIGHT, buff=0.1)
- Add Text inside cells: Text("value").move_to(cell.get_center())
- Example: Show array = [3, 7, 1, 9] as 4 rectangles with numbers inside

TREE VISUALIZATION:
- Use Circle() for nodes with Text() for values
- Use Line() or Arrow() to connect parent to children
- Position nodes hierarchically: root at UP*2, children at ORIGIN, etc.
- Example: Binary tree with labeled nodes and edges

GRAPH VISUALIZATION:
- Use Dot() or Circle() for vertices
- Use Line() or Arrow() for edges
- Add Text labels for vertex names
- Position in circular or grid layout

ALGORITHM STEPS:
- Show code snippets using Code() mobject if available, or Text with monospace
- Highlight current line with SurroundingRectangle(color=YELLOW)
- Show variable state with Text boxes
- Animate changes with Transform()
- Example: "i = 0" → "i = 1" with color change

SORTING/SEARCHING:
- Show array with numbers
- Highlight comparing elements with rectangles
- Use ReplacementTransform() for swapping
- Show pointers with Arrow() objects
- Animate step-by-step with clear visual changes

COMPLEXITY NOTATION:
- Show O(n), O(log n) etc. using MathTex(r"O(n)")
- Graph time complexity with simple Axes and curves

ALWAYS INCLUDE:
- Visual representation of the data structure
- Step-by-step animation of the algorithm
- Clear labels and annotations
- Color coding: BLUE for untouched, YELLOW for comparing, GREEN for sorted/found
"""
        elif is_chemistry:
            category_specific = """
🧪 CHEMISTRY-SPECIFIC VISUALIZATION:
- Use Circle() for atoms, different colors for elements
- Use Line() for bonds
- Show molecular structures with proper geometry
- Animate reactions with Transform()
- Use Text for element symbols (H, O, C, etc.)
"""
        elif is_physics:
            category_specific = """
⚛️ PHYSICS-SPECIFIC VISUALIZATION:
- Use Arrow() for vectors (force, velocity)
- Show motion with MoveAlongPath()
- Use Axes for graphs (position-time, velocity-time)
- Animate moving objects
- Label forces, distances, angles clearly
"""
        
        prompt = f"""Generate a complete, working Manim Community script for this YouTube Short problem.

PROBLEM DETAILS:
- Title: {problem['title']}
- Category: {problem['category']}
- Difficulty: {problem['difficulty']}
- Hook: {problem['hook']}
- Problem: {problem['problem_statement']}
- Solution Steps: {', '.join(problem.get('solution_steps') or problem.get('solution_outline') or [problem.get('solution', 'See answer')])}
- Answer: {problem['answer']}
- Audio file: {audio_file}

{category_specific}

CRITICAL REQUIREMENTS (MUST FOLLOW OR CODE WILL BE REJECTED):

0. HOOK RULE — FRAME 1 MUST HAVE MOTION:
   - NEVER start with a blank/dark screen and then fade text in
   - Frame 1 (the very first frame) must show something already moving or appearing
   - Use GrowFromCenter, Flash, DrawBorderThenFill, or SpinInFromNothing on a shape FIRST
   - Shape animation must start before any text appears
   - This is non-negotiable: viewers swipe away in <0.5 seconds if frame 1 is static

1. Scene class: "MathShort_{problem['id']}"

2. Vertical format config at top:
   config.frame_width = 9
   config.frame_height = 16
   config.pixel_width = 1080
   config.pixel_height = 1920

3. Dark background: self.camera.background_color = "#1a1a1a"

{audio_instruction}

5. LAYOUT RULE - ABSOLUTE BAN ON ORIGIN FOR TEXT:
   FORBIDDEN: title = Text("...").move_to(ORIGIN)
   FORBIDDEN: text = Text("...").shift(0)  
   FORBIDDEN: Placing multiple elements at UP, DOWN, LEFT, RIGHT without spacing
   
   REQUIRED: Use these positioning methods ONLY:
      - .to_edge(UP, buff=0.8) - for titles at top
      - .next_to(other_element, DOWN, buff=0.5) - relative positioning
      - VGroup(*texts).arrange(DOWN, buff=0.5) - auto-space multiple texts
      - .shift(UP*2.5) - precise positioning (not at ORIGIN!)
   
   GOOD EXAMPLE:
      title = Text("Title", width=6).to_edge(UP, buff=0.8)
      line1 = Text("Line 1", width=6).next_to(title, DOWN, buff=0.5)
      line2 = Text("Line 2", width=6).next_to(line1, DOWN, buff=0.5)
   
   BAD EXAMPLE (WILL BE REJECTED):
      title = Text("Title").move_to(ORIGIN)
      line1 = Text("Line 1").move_to(ORIGIN)  # OVERLAP!
      line2 = Text("Line 2").move_to(UP)      # NO SPACING!

COMPLETE WORKING TEMPLATE (FOLLOW THIS PATTERN):

```python
# SECTION 1: HOOK — CRITICAL: Motion must exist in frame 1. Never start on blank screen.
# Start with shape already animating BEFORE any text appears.
# Viewer's first frame must show something moving — this prevents swipe-away.

# Step 1a: Shape bursts into existence immediately (frame 1 = motion)
shape = Circle(radius=1.8, color=BLUE).shift(DOWN*1.5)
self.play(GrowFromCenter(shape), run_time=0.4)  # Fast — visual impact in first 0.5s
self.play(shape.animate.set_color(YELLOW).scale(1.1), run_time=0.3)

# Step 1b: Title slams in after shape is established
hook_title = Text("Amazing Math Fact!", font_size=52, color=YELLOW, weight=BOLD, width=6.5)
hook_title.to_edge(UP, buff=0.8)
self.play(Write(hook_title), run_time=0.6)

hook_subtitle = Text("Can you solve this?", font_size=42, color=WHITE, width=6)
hook_subtitle.next_to(hook_title, DOWN, buff=0.5)
self.play(FadeIn(hook_subtitle), run_time=0.4)
self.wait(1.5)
self.play(FadeOut(hook_title), FadeOut(hook_subtitle), FadeOut(shape))

# SECTION 2: PROBLEM
problem_title = Text("The Problem", font_size=48, color=BLUE, width=6)
problem_title.to_edge(UP, buff=0.8)

problem_text1 = Text("First line of problem", font_size=38, width=6)
problem_text1.next_to(problem_title, DOWN, buff=0.6)

problem_text2 = Text("Second line of problem", font_size=38, width=6)
problem_text2.next_to(problem_text1, DOWN, buff=0.4)

# Visual diagram (positioned separately)
diagram = Square(side_length=2, color=GREEN).shift(DOWN*2)

self.play(Write(problem_title))
self.play(FadeIn(problem_text1), FadeIn(problem_text2))
self.play(Create(diagram))
self.wait(3)
self.play(FadeOut(problem_title), FadeOut(problem_text1), FadeOut(problem_text2), FadeOut(diagram))

# SECTION 3: SOLUTION
solution_title = Text("The Solution", font_size=48, color=GREEN, width=6)
solution_title.to_edge(UP, buff=0.8)

step1 = Text("Step 1: Do this", font_size=36, width=6)
step1.next_to(solution_title, DOWN, buff=0.6)

# Visual for step 1
visual1 = Circle(radius=1, color=YELLOW).shift(DOWN*1.5)

self.play(Write(solution_title))
self.play(FadeIn(step1))
self.play(Create(visual1))
self.wait(2)
self.play(FadeOut(step1), FadeOut(visual1))

# SECTION 4: ANSWER
answer_box = Rectangle(width=6, height=2, stroke_color=GREEN, stroke_width=6)
answer_box.shift(UP*0.5)

answer_text = Text("Answer: 42", font_size=56, color=GREEN, weight=BOLD)
answer_text.move_to(answer_box.get_center())  # Center in box, not ORIGIN

self.play(Create(answer_box))
self.play(Write(answer_text))
self.wait(3)
```

KEY PATTERNS FROM TEMPLATE:
- EVERY title uses .to_edge(UP, buff=0.8)
- EVERY subsequent text uses .next_to(previous_element, DOWN, buff=0.5)
- Shapes use .shift(DOWN*value) to position away from text
- NEVER use .move_to(ORIGIN) for text
- NEVER place multiple texts at same position

{timing_section}
SECTION 1: HOOK (0-8 seconds)
- Show title/hook in LARGE text (font_size=50-55, YELLOW, BOLD, width=6.5)
- ADD VISUAL HOOK: animated shape/icon related to problem
  * For probability: spinning dice/coins (Circle with number)
  * For geometry: rotating triangle/shape
  * For numbers: animated number sequence
  * Use Create(), Rotate(), Flash() for eye-catching entrance
- Use Write() or FadeIn() for text - run_time=1.5-2s
- self.wait(2-3) to let viewer read
- FadeOut all elements with dramatic exit (shrink, rotate out)
SECTION 2: PROBLEM EXPLANATION (8-22 seconds)
- Title at top: "The Problem" (BLUE, font_size=48, width=6)
- Show problem statement clearly (font_size=36-40, width=6)
- Break into 2-3 TEXT OBJECTS if long (avoid overlap!)
- Position carefully: first at UP*2, second at UP*0.5, third at DOWN*1
- CRITICAL: ADD VISUAL DIAGRAM/ILLUSTRATION:
  * For probability: Show circles/dots representing items
  * For geometry: Draw the actual shapes (Triangle, Circle, Polygon)
  * For algebra: Show number line or grid
  * Use VGroup to organize related visual elements
  * Animate creation with Create() or FadeIn()
  * Color code: BLUE_E for problem elements
- Use self.wait(3-4) so viewer can READ the problem
- Ensure NO overlapping text
SECTION 3: SOLUTION WALKTHROUGH (22-48 seconds)
- Clear old elements first: self.play(*[FadeOut(mob) for mob in self.mobjects])
- Title: "The Solution" (GREEN, font_size=48, width=5, top edge)
- Walk through EACH solution step (3-4 steps)
- CRITICAL: EACH STEP MUST HAVE ANIMATED VISUALS:
  * Step text at top (font_size=32-36, width=6)
  * ANIMATED DEMONSTRATION below:
    - For calculations: Show numbers transforming/combining
    - For geometry: Shape morphing, arrows showing relationships
    - For patterns: Sequence building step-by-step
    - Use Transform(), ReplacementTransform(), Indicate()
    - Add arrows (Arrow) to show flow/direction
    - Highlight key parts with surrounding boxes/circles
  * Example: If multiplying, show numbers → multiplication symbol → result
  * self.wait(2-3) after each step for comprehension
  * Transform or FadeOut before next step
- Show the mathematical reasoning VISUALLY not just text
- Use colors: WHITE for steps, YELLOW for highlights, GREEN for key insights
- Create "aha!" moment with dramatic Transform or Flash
SECTION 4: FINAL ANSWER (48-60 seconds)
- Clear screen completely
- Large answer box (Rectangle, stroke_width=6, GREEN)
- Final answer inside (font_size=56+, GREEN, BOLD)
- Flash() effect or glow
- self.wait(3-4) for impact

TEXT POSITIONING RULES (CRITICAL - Avoid Overlaps & Cutoffs!):
- ALL text MUST fit within safe area: width < 7 units (not 9!)
- Use .to_edge(UP, buff=0.8) or .to_edge(DOWN, buff=0.8) for titles (add buffer!)
- Use absolute positions: UP*2.5, UP*1, ORIGIN, DOWN*1, DOWN*2.5
- Check spacing with .next_to(ref, DOWN, buff=0.5)
- NEVER stack more than 3 text objects without clearing
- For long text: ALWAYS use width parameter: Text("...", width=6, font_size=36)
- Example: Text("This pattern appears in nature", width=6, font_size=40)
- Keep text centered, not too close to edges
- Break long sentences into multiple Text objects on separate lines

WARNING: LAYOUT & OVERLAP PREVENTION (NEW - CRITICAL!):
- NEVER place 2+ elements at the SAME position (e.g., both at UP)
- Use .next_to(other_element, direction, buff=0.5) for relative positioning
- Keep text and shapes SEPARATED - use different positions or .shift()
- Add spacing between elements: buff=0.5 or buff=1.0
- For multiple texts: Use VGroup().arrange(DOWN, buff=0.5) to auto-space
- Check z-index for layering: background.set_z_index(-1), foreground.set_z_index(1)
- Example good layout:
  title = Text("Title", width=6).to_edge(UP, buff=0.8)
  text1 = Text("Line 1", width=6).next_to(title, DOWN, buff=0.5)
  text2 = Text("Line 2", width=6).next_to(text1, DOWN, buff=0.5)
- Example bad layout (AVOID):
  title = Text("Title").move_to(UP)
  text = Text("More text").move_to(UP)  # X OVERLAP!

ANIMATION BEST PRACTICES:
- run_time: 1-2 seconds for most animations
- self.wait(): 2-4 seconds after important information
- Smooth transitions with FadeIn/FadeOut
- Use Transform for changing content
- Flash() and scale for emphasis
- Keep text on screen long enough to read (3+ seconds)

VISUAL ELEMENTS & MANIM TECHNIQUES:
Use these powerful Manim features for engaging visuals:

SHAPES & OBJECTS:
- Circle, Square, Rectangle, Triangle, Polygon
- NumberLine, Axes, BarChart
- Dot, Line, Arrow, CurvedArrow, DashedLine
- Example: circle = Circle(radius=1, color=BLUE)

ANIMATIONS (from Manim docs):
- Create() - draw shapes smoothly
- Write() - write text character by character  
- FadeIn(), FadeOut() - smooth appearance/disappearance
- Transform(), ReplacementTransform() - morph one object into another
- Rotate() - spin objects (e.g., Rotate(shape, PI/2))
- Indicate() - pulse/highlight objects
- Flash() - dramatic flash effect
- ApplyMethod() - animate property changes
- MoveToTarget() - smoothly move to new position
- Succession() - animate multiple things in sequence

GROUPING:
- VGroup() - group multiple objects together
- Arrange in patterns: VGroup(*items).arrange(RIGHT, buff=0.5)

COLOR CODING:
- YELLOW/GOLD - attention grabbers
- BLUE/BLUE_E - problem elements  
- GREEN - solutions/correct answers
- RED - wrong answers/mistakes
- PURPLE/PINK - highlights
- Use .set_color() or color= parameter

MATH & TEXT:
- MathTex for equations: MathTex(r"\\\\frac{{365}}{{365}}", font_size=48)
- Text with width: Text("...", width=6, font_size=40)
- Use .shift(), .move_to(), .next_to() for positioning

EXAMPLE ANIMATION PATTERNS:
- Transform objects: self.play(Transform(obj1, obj2))
- Highlight with box: box = SurroundingRectangle(text, color=YELLOW) then self.play(Create(box))
- Number sequences: Use VGroup to group multiple Text objects, then arrange(RIGHT, buff=0.3)
- Rotate for emphasis: self.play(Rotate(shape, PI/2), run_time=1) then self.play(Flash(shape))

CRITICAL CODE QUALITY RULES:
1. EVERY opening parenthesis '(' MUST have a closing ')'
2. EVERY self.play() call MUST be complete: self.play(Animation, run_time=1)
3. Test each line: count ( and ) - they MUST match
4. NO incomplete lines at end of file
5. The construct() method MUST end with proper indentation

CODE STRUCTURE TEMPLATE:
```
from manim import *

config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080  
config.pixel_height = 1920

class MathShort_PROBLEM_ID(Scene):
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # Your code here
        # ENSURE ALL PARENTHESES ARE CLOSED
        
        self.wait(1)  # Final wait
```

Generate ONLY valid, complete Python code starting with 'from manim import *'. 
Double-check that ALL parentheses, brackets, and quotes are properly closed.
No markdown, no explanations, no truncation."""

        code = self.agent.generate(prompt, max_tokens=4000, temperature=0.3)
        
        if not code:
            raise Exception("Failed to generate Manim code")
        
        # Clean up code (remove markdown formatting if present)
        if "```python" in code:
            code = code.split("```python")[1].split("```")[0]
        elif "```" in code:
            code = code.split("```")[1].split("```")[0]
        
        return code.strip()


class NarrationScriptGenerator:
    """Generate engaging narration scripts using AI"""
    
    def __init__(self, agent_type: str = "gemini"):
        """
        Initialize narration script generator
        
        Args:
            agent_type: "claude", "claude_bedrock", "gemini", or "together"
        """
        self.agent_type = agent_type
        
        if agent_type == "claude":
            self.agent = ClaudeAgent()
        elif agent_type == "claude_bedrock":
            self.agent = ClaudeBedrockAgent()
        elif agent_type == "gemini":
            self.agent = GeminiAgent()
        elif agent_type == "together":
            self.agent = TogetherAgent()
        else:
            raise ValueError(f"Unknown agent type: {agent_type}")
    
    def generate_narration(self, problem: Dict) -> str:
        """Generate engaging narration script for a problem"""
        
        prompt = f"""Create an engaging 30-60 second narration script for this math problem that will be used in a YouTube Short.

PROBLEM:
- Title: {problem['title']}
- Category: {problem['category']}
- Hook: {problem['hook']}
- Statement: {problem['problem_statement']}
- Solution: {', '.join(problem.get('solution_steps') or problem.get('solution_outline') or [problem.get('solution', 'See answer')])}
- Answer: {problem['answer']}

STYLE GUIDE:
- Conversational and enthusiastic tone
- Use "you" to engage viewer directly
- Short, punchy sentences
- Build suspense before revealing answer
- Explain the "aha!" moment
- Keep it under 150 words (30-60 seconds when spoken)
- No filler words, get straight to the point
- Use simple language (avoid jargon)

STRUCTURE:
1. Hook (10 seconds) - Grab attention with the intriguing question
2. Setup (15 seconds) - Present the problem clearly
3. Solution (25 seconds) - Walk through the clever approach
4. Reveal (10 seconds) - Emphasize the answer with enthusiasm

Generate ONLY the narration script, no formatting or explanations."""

        script = self.agent.generate(prompt, max_tokens=500, temperature=0.9)
        
        if not script:
            raise Exception("Failed to generate narration script")
        
        return script.strip()


# Example usage
if __name__ == "__main__":
    from problem_generator import ProblemGenerator
    
    # Test problem selection
    prob_gen = ProblemGenerator()
    problems = prob_gen.select_problems(count=1)
    
    if problems:
        problem = problems[0]
        print(f"Selected problem: {problem['title']}\n")
        
        # Test narration generation (Gemini)
        print("=" * 60)
        print("Testing Narration Script Generation (Gemini)")
        print("=" * 60)
        try:
            narration_gen = NarrationScriptGenerator(agent_type="gemini")
            narration = narration_gen.generate_narration(problem)
            print(f"\nGenerated Narration:\n{narration}\n")
        except Exception as e:
            print(f"Narration generation failed: {e}\n")
        
        # Test Manim code generation (Claude Bedrock)
        print("=" * 60)
        print("Testing Manim Code Generation (Claude Bedrock)")
        print("=" * 60)
        try:
            audio_file = settings.AUDIO_DIR / f"{problem['id']}_narration.mp3"
            code_gen = ManimCodeGenerator(agent_type="claude_bedrock")
            code = code_gen.generate_manim_script(problem, audio_file)
            print(f"\nGenerated Manim Code:\n{code[:500]}...\n")
        except Exception as e:
            print(f"Manim code generation failed: {e}\n")
