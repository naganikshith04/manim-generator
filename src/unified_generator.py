"""
Unified Generator - Creates synchronized Manim script + Narration together
The AI generates both at once so they match perfectly
"""
import json
from pathlib import Path
from typing import Dict, Tuple
import sys
sys.path.append(str(Path(__file__).parent.parent))

from config import settings
from src.ai_agents import ClaudeBedrockAgent


class UnifiedScriptGenerator:
    """Generate Manim script and narration together for perfect synchronization"""
    
    def __init__(self):
        self.agent = ClaudeBedrockAgent()
    
    def generate_synchronized_content(self, problem: Dict, problem_id: str) -> Tuple[str, str]:
        """
        Generate both Manim script and narration together
        
        Args:
            problem: Problem dictionary
            problem_id: Unique problem ID
            
        Returns:
            Tuple of (manim_code, narration_text)
        """
        
        prompt = f"""Generate BOTH a Manim animation script AND synchronized narration for this math problem.

PROBLEM DETAILS:
- ID: {problem_id}
- Title: {problem['title']}
- Category: {problem['category']}
- Problem Statement: {problem['problem_statement']}
- Solution Steps: {', '.join(problem['solution_steps'])}
- Answer: {problem['answer']}

YOUR TASK:
Create a 56-second YouTube Short with:
1. Manim animation script (visual)
2. Voice narration script (audio)

Both must be PERFECTLY SYNCHRONIZED - narration describes what's shown on screen.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SECTION 1: HOOK (0-8 seconds)

VISUALS:
- Large title: "{problem['title']}" (YELLOW, BOLD, font_size=52)
- Animated visual hook (spinning shape/icon)
- Dramatic entrance with Rotate(), Flash()

NARRATION (8 seconds):
"Here's a fascinating {problem['category']} puzzle. {problem['title']}. Can you solve it?"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SECTION 2: PROBLEM (8-22 seconds)

VISUALS:
- Title: "The Problem" (BLUE, font_size=48)
- Show problem statement in 2-3 text objects
- Draw diagram/illustration of the problem
- Use shapes, arrows, labels

NARRATION (14 seconds):
Read the actual problem statement: "{problem['problem_statement'][:100]}..."
Then: "Let's solve this step by step."

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SECTION 3: SOLUTION (22-48 seconds)

For each solution step, create:

VISUALS:
- Step text at top
- Animated demonstration below (shapes morphing, numbers transforming, etc.)
- Arrows showing relationships
- Highlight key parts

NARRATION (26 seconds):
Walk through each solution step:
"First, {problem['solution_steps'][0]}."
"Next, {problem['solution_steps'][1]}."
"Then, {problem['solution_steps'][2]}."
"And that gives us our answer."

CRITICAL: Narration timing must match visual animations!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SECTION 4: ANSWER (48-60 seconds)

VISUALS:
- Answer box with final answer
- Flash effect
- Large text (GREEN, font_size=56)

NARRATION (12 seconds):
"And here's the answer: {problem['answer']}. Isn't mathematics fascinating? Thanks for solving this with me!"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CRITICAL REQUIREMENTS:

MANIM CODE:
- Class name: MathShort_{problem_id}
- Vertical format config at top
- Dark background
- Total duration: 56 seconds (use self.wait() appropriately)
- NO syntax errors (check all parentheses!)
- Complete construct() method

NARRATION TEXT:
- 40-50 seconds of speech (~100-125 words)
- Describes exactly what's shown on screen
- Conversational tone
- Each section's narration matches its visuals

OUTPUT FORMAT (CRITICAL):
You MUST output in this exact format:

```python
# MANIM SCRIPT
from manim import *

config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920

class MathShort_{problem_id}(Scene):
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # Your animation code here
        # Make sure all parentheses are closed!
        
        self.wait(1)
```

```json
{{
  "narration": "Your complete narration text here. Make it 40-50 seconds when spoken (100-125 words). Describe what's shown on screen.",
  "timing": {{
    "hook": "First 8 seconds narration",
    "problem": "Next 14 seconds narration", 
    "solution": "Next 26 seconds narration",
    "answer": "Final 12 seconds narration"
  }}
}}
```

Generate both now. Ensure narration describes the visuals you create!"""

        # Generate response
        response = self.agent.generate(prompt, max_tokens=5000, temperature=0.6)
        
        if not response:
            raise Exception("Failed to generate content")
        
        # Parse response
        manim_code, narration_text = self._parse_response(response)
        
        return manim_code, narration_text
    
    def _parse_response(self, response: str) -> Tuple[str, str]:
        """Parse AI response to extract Manim code and narration"""
        
        # Extract Manim code
        if "```python" in response:
            code_parts = response.split("```python")
            if len(code_parts) > 1:
                manim_code = code_parts[1].split("```")[0].strip()
            else:
                raise Exception("Could not find Manim code in response")
        else:
            raise Exception("Response missing ```python block")
        
        # Extract narration JSON
        if "```json" in response:
            json_parts = response.split("```json")
            if len(json_parts) > 1:
                json_text = json_parts[1].split("```")[0].strip()
                narration_data = json.loads(json_text)
                narration_text = narration_data.get('narration', '')
            else:
                raise Exception("Could not find narration JSON in response")
        else:
            # Fallback: try to extract any JSON
            try:
                json_start = response.find('{')
                json_end = response.rfind('}') + 1
                if json_start >= 0 and json_end > json_start:
                    json_text = response[json_start:json_end]
                    narration_data = json.loads(json_text)
                    narration_text = narration_data.get('narration', '')
                else:
                    raise Exception("Could not find JSON in response")
            except:
                raise Exception("Response missing narration JSON")
        
        if not manim_code or not narration_text:
            raise Exception("Failed to parse Manim code or narration from response")
        
        return manim_code, narration_text


# Test the unified generator
if __name__ == "__main__":
    from src.problem_generator import ProblemGenerator
    
    # Select a problem
    prob_gen = ProblemGenerator()
    problems = prob_gen.select_problems(count=1, category='algebra')
    
    if problems:
        problem = problems[0]
        problem_id = problem['id']
        
        print("="*80)
        print(f"UNIFIED GENERATION TEST: {problem['title']}")
        print("="*80)
        
        # Generate synchronized content
        generator = UnifiedScriptGenerator()
        
        try:
            manim_code, narration = generator.generate_synchronized_content(problem, problem_id)
            
            print("\n" + "="*80)
            print("MANIM CODE (first 500 chars):")
            print("="*80)
            print(manim_code[:500] + "...")
            
            print("\n" + "="*80)
            print("NARRATION TEXT:")
            print("="*80)
            print(narration)
            
            print("\n" + "="*80)
            print("SUCCESS! Both generated together.")
            print("="*80)
            
        except Exception as e:
            print(f"\nError: {e}")