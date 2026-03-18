"""
Manim script generation module
Converts problem data into Manim animation code
"""
from pathlib import Path
from typing import Dict, List
import sys
sys.path.append(str(Path(__file__).parent.parent))

from config import settings


class ScriptBuilder:
    """Generate Manim Python scripts from problem data"""
    
    def __init__(self):
        self.templates_dir = settings.TEMPLATES_DIR
    
    def generate_script(self, problem: Dict, audio_file: Path) -> str:
        """
        Generate complete Manim script for a problem
        
        Args:
            problem: Problem dictionary with all details
            audio_file: Path to the narration audio file
            
        Returns:
            Complete Python script as string
        """
        category = problem['category']
        
        # Select template based on category
        if category == "geometry":
            return self._generate_geometry_script(problem, audio_file)
        elif category == "probability":
            return self._generate_probability_script(problem, audio_file)
        elif category == "number_theory":
            return self._generate_number_theory_script(problem, audio_file)
        elif category == "algebra":
            return self._generate_algebra_script(problem, audio_file)
        elif category == "logic_puzzles":
            return self._generate_logic_script(problem, audio_file)
        elif category == "combinatorics":
            return self._generate_combinatorics_script(problem, audio_file)
        else:
            return self._generate_generic_script(problem, audio_file)
    
    def _generate_geometry_script(self, problem: Dict, audio_file: Path) -> str:
        """Generate script for geometry problems"""
        script = f'''from manim import *

class MathShort_{problem['id']}(Scene):
    def construct(self):
        # Set background
        self.camera.background_color = "{settings.BACKGROUND_COLOR}"
        
        # Add audio
        self.add_sound("{audio_file}")
        
        # Hook - Grab attention
        hook = Text("{problem['hook']}", font_size=36, color=YELLOW)
        hook.scale(0.8)
        self.play(Write(hook), run_time=1.5)
        self.wait(1)
        self.play(FadeOut(hook))
        
        # Problem Statement
        problem_text = Text("{problem['title']}", font_size=42, color=WHITE)
        problem_text.to_edge(UP)
        self.play(FadeIn(problem_text))
        self.wait(0.5)
        
        # Main visual based on problem type
        {self._get_geometry_visual(problem)}
        
        # Solution steps
        {self._get_solution_steps(problem)}
        
        # Final answer with emphasis
        answer_text = Text("{problem['answer']}", font_size=40, color=GREEN)
        answer_bg = SurroundingRectangle(answer_text, color=GREEN, buff=0.3)
        answer_group = VGroup(answer_bg, answer_text)
        
        self.play(Create(answer_bg), Write(answer_text))
        self.play(Flash(answer_text, color=GREEN, line_length=0.3))
        self.wait(2)
'''
        return script
    
    def _get_geometry_visual(self, problem: Dict) -> str:
        """Generate geometry-specific visuals"""
        problem_id = problem['id']
        
        if 'circle' in problem['title'].lower() and 'square' in problem['title'].lower():
            return '''
        # Create square
        square = Square(side_length=2, color=BLUE)
        self.play(Create(square))
        self.wait(0.5)
        
        # Create circle around square
        circle = Circle(radius=1.414, color=RED)  # radius = side * sqrt(2) / 2
        self.play(Create(circle))
        self.wait(0.5)
        
        # Shade region
        shaded = Difference(circle, square, color=YELLOW, fill_opacity=0.5)
        self.play(FadeIn(shaded))
        self.wait(1)
'''
        elif 'triangle' in problem['title'].lower():
            return '''
        # Create coordinate plane (small)
        plane = NumberPlane(
            x_range=[-1, 8, 1],
            y_range=[-1, 5, 1],
            x_length=5,
            y_length=3,
            background_line_style={"stroke_opacity": 0.3}
        ).scale(0.6).shift(UP*0.5)
        
        # Create triangle
        triangle = Polygon(
            plane.c2p(0, 0),
            plane.c2p(6, 0),
            plane.c2p(3, 4),
            color=BLUE,
            fill_opacity=0.5
        )
        
        self.play(Create(plane))
        self.play(Create(triangle))
        self.wait(1)
'''
        else:
            return '''
        # Generic geometric shape
        shape = RegularPolygon(n=6, color=BLUE, fill_opacity=0.5)
        self.play(Create(shape))
        self.wait(1)
'''
    
    def _get_solution_steps(self, problem: Dict) -> str:
        """Generate animation code for solution steps"""
        steps_code = '''
        # Show solution steps
        steps = VGroup()
'''
        for i, step in enumerate(problem['solution_steps'][:3]):  # Limit to 3 steps for brevity
            # Truncate long steps
            step_text = step[:60] + "..." if len(step) > 60 else step
            steps_code += f'''
        step{i+1} = Text("{step_text}", font_size=24, color=WHITE)
        step{i+1}.to_edge(DOWN).shift(UP*{2-i*0.8})
        steps.add(step{i+1})
'''
        
        steps_code += '''
        for step in steps:
            self.play(FadeIn(step, shift=UP*0.3), run_time=0.8)
            self.wait(0.5)
        
        self.play(FadeOut(steps))
'''
        return steps_code
    
    def _generate_probability_script(self, problem: Dict, audio_file: Path) -> str:
        """Generate script for probability problems"""
        return f'''from manim import *
import random

class MathShort_{problem['id']}(Scene):
    def construct(self):
        self.camera.background_color = "{settings.BACKGROUND_COLOR}"
        self.add_sound("{audio_file}")
        
        # Hook
        hook = Text("{problem['hook']}", font_size=36, color=YELLOW)
        self.play(Write(hook), run_time=1.5)
        self.wait(1)
        self.play(FadeOut(hook))
        
        # Title
        title = Text("{problem['title']}", font_size=42)
        title.to_edge(UP)
        self.play(FadeIn(title))
        
        # Probability visualization
        {self._get_probability_visual(problem)}
        
        # Answer
        answer = Text("{problem['answer']}", font_size=36, color=GREEN)
        answer_box = SurroundingRectangle(answer, color=GREEN, buff=0.3)
        self.play(Create(answer_box), Write(answer))
        self.wait(2)
'''
    
    def _get_probability_visual(self, problem: Dict) -> str:
        """Generate probability-specific visuals"""
        if 'monty hall' in problem['title'].lower():
            return '''
        # Three doors
        doors = VGroup(*[
            Rectangle(height=2, width=1, color=BLUE)
            for _ in range(3)
        ]).arrange(RIGHT, buff=1)
        
        door_labels = VGroup(*[
            Text(f"Door {i+1}", font_size=24).next_to(doors[i], UP)
            for i in range(3)
        ])
        
        self.play(Create(doors), Write(door_labels))
        self.wait(1)
        
        # Show selection
        selection = Arrow(start=DOWN, end=UP, color=YELLOW).next_to(doors[0], DOWN)
        self.play(GrowArrow(selection))
        self.wait(0.5)
        
        # Reveal goat
        goat = Text("🐐", font_size=48).move_to(doors[2])
        self.play(FadeIn(goat))
        self.wait(1)
'''
        elif 'birthday' in problem['title'].lower():
            return '''
        # Show people appearing
        people = VGroup(*[
            Dot(color=random_color(), radius=0.15)
            for _ in range(23)
        ]).arrange_in_grid(rows=5, cols=5, buff=0.3)
        
        self.play(LaggedStart(*[FadeIn(p) for p in people], lag_ratio=0.05))
        self.wait(1)
        
        # Show connection
        line = Line(people[5].get_center(), people[12].get_center(), color=RED, stroke_width=3)
        self.play(Create(line))
        self.wait(1)
'''
        else:
            return '''
        # Generic probability visualization
        bar1 = Rectangle(height=2, width=0.5, color=BLUE, fill_opacity=0.7).shift(LEFT)
        bar2 = Rectangle(height=3, width=0.5, color=RED, fill_opacity=0.7).shift(RIGHT)
        
        self.play(GrowFromEdge(bar1, DOWN), GrowFromEdge(bar2, DOWN))
        self.wait(1)
'''
    
    def _generate_generic_script(self, problem: Dict, audio_file: Path) -> str:
        """Generate generic script for any problem type"""
        return f'''from manim import *

class MathShort_{problem['id']}(Scene):
    def construct(self):
        self.camera.background_color = "{settings.BACKGROUND_COLOR}"
        self.add_sound("{audio_file}")
        
        # Hook
        hook = Text("{problem['hook']}", font_size=36, color=YELLOW, line_spacing=1.2)
        hook.scale_to_fit_width(config.frame_width - 2)
        self.play(Write(hook), run_time=2)
        self.wait(1.5)
        self.play(FadeOut(hook))
        
        # Title
        title = Text("{problem['title']}", font_size=48, weight=BOLD)
        title.to_edge(UP)
        self.play(FadeIn(title, shift=DOWN))
        self.wait(0.5)
        
        # Problem statement
        problem_text = Text(
            "{problem['problem_statement'][:100]}...",
            font_size=28,
            line_spacing=1.3
        )
        problem_text.scale_to_fit_width(config.frame_width - 2)
        self.play(Write(problem_text), run_time=3)
        self.wait(2)
        self.play(FadeOut(problem_text))
        
        # Answer with flair
        answer = Text("{problem['answer']}", font_size=42, color=GREEN, weight=BOLD)
        answer.scale_to_fit_width(config.frame_width - 2)
        answer_box = SurroundingRectangle(answer, color=GREEN, buff=0.5, corner_radius=0.2)
        
        self.play(Create(answer_box))
        self.play(Write(answer), run_time=1.5)
        self.play(Flash(answer, color=GREEN, line_length=0.5, num_lines=20))
        self.wait(2)
'''
    
    # Placeholder methods for other categories
    def _generate_number_theory_script(self, problem: Dict, audio_file: Path) -> str:
        return self._generate_generic_script(problem, audio_file)
    
    def _generate_algebra_script(self, problem: Dict, audio_file: Path) -> str:
        return self._generate_generic_script(problem, audio_file)
    
    def _generate_logic_script(self, problem: Dict, audio_file: Path) -> str:
        return self._generate_generic_script(problem, audio_file)
    
    def _generate_combinatorics_script(self, problem: Dict, audio_file: Path) -> str:
        return self._generate_generic_script(problem, audio_file)
    
    def save_script(self, script: str, output_path: Path, problem_id: str) -> Path:
        """Save generated script to file"""
        output_file = output_path / f"{problem_id}.py"
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(script)
        
        print(f"✓ Saved Manim script to {output_file}")
        return output_file


# Example usage
if __name__ == "__main__":
    from problem_generator import ProblemGenerator
    
    # Get a test problem
    prob_gen = ProblemGenerator()
    problems = prob_gen.select_problems(count=1)
    
    if problems:
        problem = problems[0]
        
        # Generate script
        builder = ScriptBuilder()
        audio_file = settings.AUDIO_DIR / f"{problem['id']}_narration.mp3"
        script = builder.generate_script(problem, audio_file)
        
        # Save script
        output_file = builder.save_script(
            script=script,
            output_path=settings.SCRIPTS_DIR,
            problem_id=problem['id']
        )
        
        print(f"\n=== Generated Script Preview ===")
        print(script[:500] + "...")
