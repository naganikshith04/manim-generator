"""
Synchronized Script and Narration Generator

Generates Manim script and narration together with exact timestamps.
Both script and voice follow the same timing from the start - no drift possible!

Like animation studios: timing is planned first, then everything follows.
"""
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class SynchronizedGenerator:
    """Generate Manim script and narration with synchronized timing"""
    
    def __init__(self, code_generator):
        """
        Args:
            code_generator: ManimCodeGenerator instance (Claude/Gemini)
        """
        self.code_generator = code_generator
    
    def generate_synchronized(self, problem: Dict, target_duration: float = 60.0) -> Dict:
        """
        Generate Manim script and timed narration together
        
        Returns:
            {
                'manim_script': str,
                'narration_segments': [
                    {'start': 0.0, 'end': 7.5, 'text': '...'},
                    {'start': 7.5, 'end': 21.3, 'text': '...'},
                ],
                'total_duration': 60.0,
                'sections': {...}
            }
        """
        logger.info(f"🎬 Generating synchronized script for {problem['id']}")
        
        # Generate with timing instructions
        prompt = self._build_synchronized_prompt(problem, target_duration)
        
        # Call AI (Claude) to generate BOTH script and narration
        response = self.code_generator.agent.generate(
            prompt=prompt,
            max_tokens=6000,
            temperature=0.7
        )
        
        if not response:
            raise ValueError("AI generation failed")
        
        # Parse the response
        parsed = self._parse_synchronized_response(response)
        
        # Validate timing adds up
        total = sum(s['duration'] for s in parsed['sections'].values())
        logger.info(f"✓ Generated script with {len(parsed['narration_segments'])} segments")
        logger.info(f"✓ Total duration: {total:.1f}s (target: {target_duration:.1f}s)")
        
        if abs(total - target_duration) > 3:
            logger.warning(f"⚠ Duration mismatch: {total:.1f}s vs {target_duration:.1f}s")
        
        return parsed
    
    def _build_synchronized_prompt(self, problem: Dict, target_duration: float) -> str:
        """Build prompt that requests synchronized script + narration"""
        
        prompt = f"""Generate a complete Manim script AND synchronized narration for this math problem.

CRITICAL: You must output BOTH the Manim Python code AND the timed narration script in ONE response.

PROBLEM:
- ID: {problem['id']}
- Title: {problem['title']}
- Category: {problem['category']}
- Problem: {problem['problem_statement']}
- Solution: {', '.join(problem.get('solution_steps', []))}
- Answer: {problem['answer']}

TARGET DURATION: {target_duration:.1f} seconds total

OUTPUT FORMAT:
You must output in this EXACT format:

```python
# === MANIM SCRIPT START ===
from manim import *

config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920

class MathShort_{problem['id']}(Scene):
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # === SECTION 1: HOOK (7.5s) ===
        # Narration: "Here's a fascinating geometry puzzle..."
        title = Text("The Puzzle", font_size=52, color=YELLOW, weight=BOLD, width=7)
        self.play(Write(title), run_time=2)
        self.wait(5.5)  # Total section: 7.5s
        self.play(FadeOut(title))
        
        # === SECTION 2: PROBLEM (13.8s) ===
        # Narration: "We need to find the area of this shape..."
        problem_text = Text("Find the area", font_size=40, width=6)
        self.play(FadeIn(problem_text), run_time=1.5)
        self.wait(12.3)  # Total section: 13.8s
        self.play(FadeOut(problem_text))
        
        # === SECTION 3: SOLUTION (30.2s) ===
        # Narration: "Let's solve this step by step..."
        solution_text = Text("Step 1: ...", font_size=36, width=6)
        self.play(Write(solution_text), run_time=2)
        self.wait(28.2)  # Total section: 30.2s
        self.play(FadeOut(solution_text))
        
        # === SECTION 4: ANSWER (8.5s) ===
        # Narration: "The answer is 42 square units!"
        answer_text = Text("Answer: 42", font_size=56, color=GREEN, weight=BOLD)
        self.play(FadeIn(answer_text), run_time=1.5)
        self.wait(7)  # Total section: 8.5s
# === MANIM SCRIPT END ===
```

```narration
# === NARRATION SCRIPT START ===
[SECTION: HOOK | 0.0-7.5s | 7.5s]
Here's a fascinating geometry puzzle. Can you solve it before the timer runs out?

[SECTION: PROBLEM | 7.5-21.3s | 13.8s]
We need to find the area of a complex shape. Look carefully at the dimensions and think about how you might break it down.

[SECTION: SOLUTION | 21.3-51.5s | 30.2s]
Let's solve this step by step. First, we identify the individual shapes. Then we calculate each area separately. Finally, we add them together to get the total area.

[SECTION: ANSWER | 51.5-60.0s | 8.5s]
The answer is 42 square units! Isn't math beautiful when it all comes together?
# === NARRATION SCRIPT END ===
```

TIMING RULES (CRITICAL):

1. **Target duration: {target_duration:.1f}s total**

2. **Section distribution** (approximate):
   - Hook: 10-15% (~{target_duration * 0.125:.1f}s)
   - Problem: 20-25% (~{target_duration * 0.225:.1f}s)
   - Solution: 45-50% (~{target_duration * 0.475:.1f}s)
   - Answer: 12-15% (~{target_duration * 0.125:.1f}s)

3. **Manim timing formula**:
   - Section duration = sum(run_time in animations) + sum(wait())
   - Example: `run_time=2` + `wait(5.5)` = 7.5s section
   
4. **Narration timing**:
   - Must match EXACTLY the section durations in Manim
   - Format: `[SECTION: NAME | start-end | duration]`
   - Text should be speakable in that time (~150 words/min)

5. **Synchronization**:
   - Narration text for "HOOK" plays during "SECTION 1: HOOK" in Manim
   - Both have identical start/end times
   - No overlap, no gaps

CONTENT REQUIREMENTS:

**Manim Script:**
- Vertical format (1080x1920)
- Dark background (#1a1a1a)
- Large, readable text (font_size 40-56)
- Clear visual elements (shapes, diagrams)
- Smooth animations
- EXACT section comments with durations

**Narration Script:**
- Clear, engaging language
- ~150 words per minute pace
- Match educational content to Manim visuals
- Natural flow between sections
- Precise timing markers

EXAMPLE TIMING CALCULATION:

Section 2: Problem (target: 13.8s)
- `FadeIn(text, run_time=1.5)` = 1.5s
- `Create(shape, run_time=2)` = 2.0s
- `wait(10.3)` = 10.3s
- **Total: 13.8s ✓**

Now generate for the given problem with {target_duration:.1f}s total duration!
"""
        
        return prompt
    
    def _parse_synchronized_response(self, response: str) -> Dict:
        """
        Parse AI response to extract Manim script and narration segments
        
        Returns:
            {
                'manim_script': str,
                'narration_segments': List[Dict],
                'sections': Dict,
                'total_duration': float
            }
        """
        # Extract Manim script
        manim_match = re.search(
            r'# === MANIM SCRIPT START ===\n(.*?)\n# === MANIM SCRIPT END ===',
            response,
            re.DOTALL
        )
        
        if not manim_match:
            # Fallback: look for python code block
            manim_match = re.search(r'```python\n(.*?)```', response, re.DOTALL)
        
        manim_script = manim_match.group(1).strip() if manim_match else None
        
        if not manim_script:
            raise ValueError("Could not extract Manim script from response")
        
        # Extract narration script
        narration_match = re.search(
            r'# === NARRATION SCRIPT START ===\n(.*?)\n# === NARRATION SCRIPT END ===',
            response,
            re.DOTALL
        )
        
        if not narration_match:
            # Fallback: look for narration code block
            narration_match = re.search(r'```narration\n(.*?)```', response, re.DOTALL)
        
        narration_text = narration_match.group(1).strip() if narration_match else None
        
        if not narration_text:
            raise ValueError("Could not extract narration script from response")
        
        # Parse narration segments
        segments = []
        sections = {}
        
        # Pattern: [SECTION: HOOK | 0.0-7.5s | 7.5s]
        segment_pattern = r'\[SECTION:\s*(\w+)\s*\|\s*([\d.]+)-([\d.]+)s\s*\|\s*([\d.]+)s\]\s*\n(.*?)(?=\n\[SECTION:|$)'
        
        for match in re.finditer(segment_pattern, narration_text, re.DOTALL):
            section_name = match.group(1).strip()
            start = float(match.group(2))
            end = float(match.group(3))
            duration = float(match.group(4))
            text = match.group(5).strip()
            
            segment = {
                'section': section_name,
                'start': start,
                'end': end,
                'duration': duration,
                'text': text
            }
            
            segments.append(segment)
            sections[section_name.lower()] = {
                'start': start,
                'end': end,
                'duration': duration,
                'text': text
            }
        
        if not segments:
            raise ValueError("Could not parse narration segments")
        
        total_duration = segments[-1]['end']
        
        return {
            'manim_script': manim_script,
            'narration_segments': segments,
            'sections': sections,
            'total_duration': total_duration
        }
    
    def validate_synchronization(self, generated: Dict) -> Dict:
        """
        Validate that Manim script and narration have matching timing
        
        Returns:
            {
                'valid': bool,
                'errors': List[str],
                'warnings': List[str]
            }
        """
        errors = []
        warnings = []
        
        # Extract timing comments from Manim script
        manim_sections = self._extract_manim_timing(generated['manim_script'])
        narration_sections = generated['sections']
        
        # Check each section matches
        for section_name in narration_sections:
            manim_duration = manim_sections.get(section_name, {}).get('duration')
            narr_duration = narration_sections[section_name]['duration']
            
            if manim_duration is None:
                errors.append(f"Section '{section_name}' missing in Manim script")
                continue
            
            diff = abs(manim_duration - narr_duration)
            
            if diff > 1.0:
                errors.append(
                    f"Section '{section_name}' timing mismatch: "
                    f"Manim={manim_duration:.1f}s, Narration={narr_duration:.1f}s"
                )
            elif diff > 0.3:
                warnings.append(
                    f"Section '{section_name}' slight mismatch: Δ{diff:.1f}s"
                )
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    def _extract_manim_timing(self, manim_script: str) -> Dict:
        """Extract section timing from Manim script comments"""
        sections = {}
        
        # Pattern: # === SECTION 1: HOOK (7.5s) ===
        pattern = r'#\s*===\s*SECTION\s*\d+:\s*(\w+)\s*\(([\d.]+)s\)\s*==='
        
        for match in re.finditer(pattern, manim_script):
            section_name = match.group(1).strip().lower()
            duration = float(match.group(2))
            
            sections[section_name] = {'duration': duration}
        
        return sections


# Example usage
if __name__ == "__main__":
    import sys
    from pathlib import Path
    
    sys.path.insert(0, str(Path(__file__).parent.parent))
    
    from config import settings
    from src.ai_agents import ManimCodeGenerator
    
    # Test problem
    test_problem = {
        'id': 'test_sync_001',
        'title': 'Square Area Puzzle',
        'category': 'geometry',
        'problem_statement': 'A square with side length 4 is inscribed in a circle. What is the area between them?',
        'solution_steps': [
            'Find diagonal of square: 4√2',
            'Circle diameter = diagonal = 4√2',
            'Circle area: π(2√2)² = 8π',
            'Square area: 4² = 16',
            'Difference: 8π - 16 ≈ 9.13'
        ],
        'answer': '8π - 16 ≈ 9.13 square units'
    }
    
    # Initialize
    code_gen = ManimCodeGenerator(agent_type="claude_bedrock")
    sync_gen = SynchronizedGenerator(code_gen)
    
    print("="*60)
    print("TESTING SYNCHRONIZED GENERATION")
    print("="*60)
    
    # Generate
    result = sync_gen.generate_synchronized(test_problem, target_duration=60.0)
    
    print(f"\n✓ Generated!")
    print(f"  Total duration: {result['total_duration']:.1f}s")
    print(f"  Segments: {len(result['narration_segments'])}")
    
    print("\nSections:")
    for name, section in result['sections'].items():
        print(f"  {name}: {section['duration']:.1f}s ({section['start']:.1f}-{section['end']:.1f})")
    
    # Validate
    validation = sync_gen.validate_synchronization(result)
    
    print(f"\nValidation: {'✓ PASS' if validation['valid'] else '✗ FAIL'}")
    if validation['errors']:
        print("Errors:")
        for err in validation['errors']:
            print(f"  - {err}")
    if validation['warnings']:
        print("Warnings:")
        for warn in validation['warnings']:
            print(f"  - {warn}")
    
    # Save outputs
    output_dir = Path("output/test_sync")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    script_file = output_dir / "test_sync_001.py"
    with open(script_file, 'w') as f:
        f.write(result['manim_script'])
    
    narration_file = output_dir / "test_sync_001_narration.json"
    with open(narration_file, 'w') as f:
        json.dump(result['narration_segments'], f, indent=2)
    
    print(f"\n✓ Saved:")
    print(f"  Script: {script_file}")
    print(f"  Narration: {narration_file}")
