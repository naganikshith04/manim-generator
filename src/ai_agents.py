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
    
    def __init__(self, model_name: str = "gemini-2.5-flash"):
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
🎯 AUDIO TIMING SYNCHRONIZATION (CRITICAL!)
{'='*80}

{timing_instructions}

⚠️  YOUR ANIMATIONS MUST MATCH THESE EXACT DURATIONS!
⚠️  Use self.wait() to fill remaining time in each section.
⚠️  Total video duration = total audio duration (shown above)

{'='*80}
"""
        else:
            timing_section = "\n\nSTRICT TIMING STRUCTURE (Total 45-60 seconds):"
        
        prompt = f"""Generate a complete, working Manim Community script for this YouTube Short math problem.

PROBLEM DETAILS:
- Title: {problem['title']}
- Category: {problem['category']}
- Difficulty: {problem['difficulty']}
- Hook: {problem['hook']}
- Problem: {problem['problem_statement']}
- Solution Steps: {', '.join(problem['solution_steps'])}
- Answer: {problem['answer']}
- Audio file: {audio_file}

CRITICAL REQUIREMENTS:
1. Scene class: "MathShort_{problem['id']}"
2. Vertical format config at top:
   config.frame_width = 9
   config.frame_height = 16
   config.pixel_width = 1080
   config.pixel_height = 1920
3. Dark background: self.camera.background_color = "#1a1a1a"
{audio_instruction}
{timing_section}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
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
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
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
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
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
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SECTION 4: FINAL ANSWER (48-60 seconds)
- Clear screen completely
- Large answer box (Rectangle, stroke_width=6, GREEN)
- Final answer inside (font_size=56+, GREEN, BOLD)
- Flash() effect or glow
- self.wait(3-4) for impact
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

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

        code = self.agent.generate(prompt, max_tokens=4000, temperature=0.5)
        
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
- Solution: {', '.join(problem['solution_steps'])}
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
