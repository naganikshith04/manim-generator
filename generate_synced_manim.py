"""
Synced Manim Script Generator

Generates Manim scripts with proper audio synchronization
using measured audio durations from audio_sync_generator.py
"""
import json
from pathlib import Path
from typing import Dict


class SyncedManimGenerator:
    """Generate Manim scripts with audio sync"""
    
    TEMPLATE_HEADER = """from manim import *
import json

config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920

class MathShort_{problem_id}(Scene):
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # Load timing configuration
        timing_file = Path(__file__).parent / "{problem_id}_manim_timing.json"
        with open(timing_file) as f:
            timing = json.load(f)
"""
    
    def generate_script(self, problem: Dict, problem_id: str, 
                       timing_file: Path, output_file: Path) -> Path:
        """
        Generate synced Manim script
        
        Args:
            problem: Problem dictionary
            problem_id: Problem identifier
            timing_file: Path to timing JSON from audio_sync_generator
            output_file: Where to save the Manim script
            
        Returns:
            Path to generated script
        """
        # Load timing data
        with open(timing_file) as f:
            timing = json.load(f)
        
        # Generate script content
        script_lines = []
        
        # Header
        header = self.TEMPLATE_HEADER.format(problem_id=problem_id)
        script_lines.append(header)
        
        # Section 1: Hook
        script_lines.append(self._generate_hook_section(problem, timing))
        
        # Section 2: Problem
        script_lines.append(self._generate_problem_section(problem, timing))
        
        # Section 3: Solution
        script_lines.append(self._generate_solution_section(problem, timing))
        
        # Section 4: Answer
        script_lines.append(self._generate_answer_section(problem, timing))
        
        # Write to file
        full_script = "\n".join(script_lines)
        
        with open(output_file, 'w') as f:
            f.write(full_script)
        
        print(f"✓ Generated synced Manim script: {output_file}")
        return output_file
    
    def _generate_hook_section(self, problem: Dict, timing: Dict) -> str:
        """Generate hook section with proper timing"""
        hook_duration = timing['hook']['duration']
        title = problem.get('title', 'Mathematical Problem')
        
        return f"""
        # ========================================
        # SECTION 1: HOOK
        # Duration: {hook_duration:.2f} seconds
        # ========================================
        
        hook_title = Text("{title}", 
                         font_size=52, color=YELLOW, weight=BOLD, width=7)
        hook_title.to_edge(UP, buff=1.5)
        
        # Animations synced to audio duration
        animation_time = 2.0
        self.play(Write(hook_title), run_time=animation_time)
        
        # Wait for rest of narration
        remaining_time = {hook_duration:.2f} - animation_time
        if remaining_time > 0:
            self.wait(remaining_time)
        
        # Clear for next section
        self.play(FadeOut(hook_title), run_time=0.5)
"""
    
    def _generate_problem_section(self, problem: Dict, timing: Dict) -> str:
        """Generate problem section with proper timing"""
        problem_duration = timing['problem']['duration']
        problem_statement = problem.get('problem_statement', 'Problem statement')
        
        # Split into lines if too long
        if len(problem_statement) > 150:
            # Truncate for display
            problem_display = problem_statement[:150] + "..."
        else:
            problem_display = problem_statement
        
        return f"""
        # ========================================
        # SECTION 2: PROBLEM
        # Duration: {problem_duration:.2f} seconds
        # ========================================
        
        problem_title = Text("The Problem", 
                           font_size=48, color=BLUE, weight=BOLD)
        problem_title.to_edge(UP, buff=0.8)
        
        problem_text = Text(\"\"\"{problem_display}\"\"\",
                          font_size=36, color=WHITE, width=7)
        problem_text.move_to(ORIGIN)
        
        # Animations
        animation_time = 0.0
        self.play(Write(problem_title), run_time=1.0)
        animation_time += 1.0
        
        self.play(FadeIn(problem_text), run_time=1.5)
        animation_time += 1.5
        
        # Wait for narration to finish
        remaining_time = {problem_duration:.2f} - animation_time
        if remaining_time > 0:
            self.wait(remaining_time)
        
        # Clear
        self.play(*[FadeOut(mob) for mob in [problem_title, problem_text]], 
                 run_time=0.5)
"""
    
    def _generate_solution_section(self, problem: Dict, timing: Dict) -> str:
        """Generate solution section with proper timing"""
        solution_duration = timing['solution']['duration']
        steps = problem.get('solution_steps', [])
        
        # Generate step display code
        if steps:
            step_displays = []
            for i, step in enumerate(steps[:4], 1):  # Max 4 steps
                step_clean = step.replace('"', '\\"').replace('\n', ' ')
                step_displays.append(f'            "{i}. {step_clean}"')
            steps_str = ",\n".join(step_displays)
        else:
            steps_str = '            "Working through the solution..."'
        
        return f"""
        # ========================================
        # SECTION 3: SOLUTION
        # Duration: {solution_duration:.2f} seconds
        # ========================================
        
        solution_title = Text("Solution", 
                            font_size=48, color=GREEN, weight=BOLD)
        solution_title.to_edge(UP, buff=0.8)
        
        # Solution steps
        steps = [
{steps_str}
        ]
        
        # Show title
        animation_time = 0.0
        self.play(Write(solution_title), run_time=1.0)
        animation_time += 1.0
        
        # Show steps progressively
        step_texts = VGroup()
        for i, step in enumerate(steps):
            step_text = Text(step, font_size=32, color=WHITE, width=7.5)
            step_text.move_to(UP * (2 - i * 1.2))
            step_texts.add(step_text)
        
        for step_text in step_texts:
            self.play(FadeIn(step_text), run_time=0.5)
            animation_time += 0.5
        
        # Wait for narration
        remaining_time = {solution_duration:.2f} - animation_time
        if remaining_time > 0:
            self.wait(remaining_time)
        
        # Clear
        self.play(FadeOut(solution_title), FadeOut(step_texts), run_time=0.5)
"""
    
    def _generate_answer_section(self, problem: Dict, timing: Dict) -> str:
        """Generate answer section with proper timing"""
        answer_duration = timing['answer']['duration']
        answer = problem.get('answer', 'Solution')
        
        return f"""
        # ========================================
        # SECTION 4: ANSWER
        # Duration: {answer_duration:.2f} seconds
        # ========================================
        
        answer_title = Text("Answer", 
                          font_size=52, color=GOLD, weight=BOLD)
        answer_title.to_edge(UP, buff=1.0)
        
        answer_text = Text(\"\"\"{answer}\"\"\",
                         font_size=44, color=YELLOW, weight=BOLD, width=7)
        answer_text.move_to(ORIGIN)
        
        # Final animations
        animation_time = 0.0
        self.play(Write(answer_title), run_time=1.0)
        animation_time += 1.0
        
        self.play(FadeIn(answer_text, scale=1.2), run_time=1.5)
        animation_time += 1.5
        
        # Wait for closing narration
        remaining_time = {answer_duration:.2f} - animation_time
        if remaining_time > 0:
            self.wait(remaining_time)
        
        # Final fade
        self.play(FadeOut(answer_title), FadeOut(answer_text), run_time=1.0)
"""


def main():
    """Test synced Manim generation"""
    
    # Example problem
    problem = {
        'title': 'The Wheel Radius Mystery',
        'category': 'physics',
        'problem_statement': 'Why do the top spokes of a moving wheel look blurrier than the bottom spokes?',
        'solution_steps': [
            "The wheel's center moves forward at velocity v",
            "Points on wheel have rotation + translation",
            "At top: v_rotation + v_translation = 2v",
            "At bottom (ground contact): v_rotation - v_translation = 0"
        ],
        'answer': 'Top moves at 2v, bottom at 0v (instantaneously at rest)'
    }
    
    problem_id = "geometry_018"
    timing_file = Path("output/audio_sync") / f"{problem_id}_manim_timing.json"
    output_file = Path("output/scripts") / f"{problem_id}_synced.py"
    
    # Check if timing file exists
    if not timing_file.exists():
        print(f"Error: Timing file not found: {timing_file}")
        print("Run audio_sync_integration.py first to generate timing data")
        return
    
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Generate script
    generator = SyncedManimGenerator()
    result = generator.generate_script(
        problem=problem,
        problem_id=problem_id,
        timing_file=timing_file,
        output_file=output_file
    )
    
    print("\n" + "="*70)
    print("✓ Synced Manim script generated successfully!")
    print("="*70)
    print(f"\nScript: {result}")
    print(f"Timing: {timing_file}")
    print("\nTo render:")
    print(f"  manim -pql {result} MathShort_{problem_id}")


if __name__ == "__main__":
    main()
