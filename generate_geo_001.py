"""
Generate geometry problem geo_001 with Edge TTS voiceover
Square Inside a Circle problem
"""
from manim import *
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent / 'src'))

from manim_voiceover import VoiceoverScene
from edge_tts_service import EdgeTTSService

# Configure for YouTube Shorts
config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920


class SquareInCircle(VoiceoverScene):
    """Geometry Problem: Square Inside a Circle"""
    
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # Setup Edge TTS (cache_dir handled automatically by manim-voiceover)
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        # SECTION 1: HOOK
        with self.voiceover(text="Can you find the area of this shaded region in 10 seconds?") as tracker:
            title = Text("Square Inside a Circle", 
                        font_size=52, color=YELLOW, weight=BOLD, width=7)
            title.to_edge(UP, buff=1.5)
            self.play(Write(title), run_time=2)
        
        self.play(FadeOut(title))
        
        # SECTION 2: PROBLEM SETUP
        with self.voiceover(text="A square with side length 4 is inscribed in a circle. What is the area of the shaded region between the circle and the square?") as tracker:
            problem_text = Text("Side length = 4", 
                              font_size=40, color=BLUE, width=6)
            problem_text.to_edge(UP, buff=0.8)
            self.play(Write(problem_text))
            
            # Draw the square
            square = Square(side_length=3, color=GREEN, stroke_width=5)
            square.move_to(ORIGIN)
            
            # Draw the circle (radius = diagonal/2 = 4√2/2 = 2√2)
            circle = Circle(radius=3 * 0.707, color=BLUE, stroke_width=5)
            circle.move_to(ORIGIN)
            
            self.play(Create(square), run_time=1.5)
            self.play(Create(circle), run_time=1.5)
            
            # Add side length label
            side_label = MathTex("4", font_size=36, color=WHITE)
            side_label.next_to(square, RIGHT, buff=0.3)
            self.play(Write(side_label))
        
        self.play(FadeOut(problem_text))
        
        # SECTION 3: SOLUTION
        with self.voiceover(text="Here's the trick: the diagonal of the square equals the circle's diameter. Using the Pythagorean theorem, that's 4 root 2.") as tracker:
            # Show diagonal
            diagonal = Line(
                square.get_corner(DL), 
                square.get_corner(UR),
                color=YELLOW, stroke_width=4
            )
            self.play(Create(diagonal))
            
            diagonal_label = MathTex(r"d = 4\sqrt{2}", font_size=36, color=YELLOW)
            diagonal_label.next_to(diagonal, UP, buff=0.2)
            self.play(Write(diagonal_label))
        
        with self.voiceover(text="So the circle's area is 8 pi. The square's area is 16.") as tracker:
            # Move to show calculations
            self.play(
                FadeOut(side_label),
                FadeOut(diagonal),
                FadeOut(diagonal_label),
                square.animate.scale(0.6).to_edge(LEFT),
                circle.animate.scale(0.6).to_edge(LEFT)
            )
            
            # Circle area
            circle_calc = MathTex(
                r"A_{circle} = \pi r^2 = \pi (2\sqrt{2})^2 = 8\pi",
                font_size=32
            )
            circle_calc.move_to(UP * 1.5 + RIGHT * 2)
            self.play(Write(circle_calc))
            
            # Square area
            square_calc = MathTex(
                r"A_{square} = 4^2 = 16",
                font_size=32
            )
            square_calc.move_to(UP * 0.3 + RIGHT * 2)
            self.play(Write(square_calc))
        
        with self.voiceover(text="Subtract them, and you get 8 pi minus 16, which is about 9.13 square units!") as tracker:
            # Final answer
            final_calc = MathTex(
                r"A_{shaded} = 8\pi - 16",
                font_size=36,
                color=YELLOW
            )
            final_calc.move_to(DOWN * 0.8 + RIGHT * 2)
            self.play(Write(final_calc))
            
            # Numerical answer
            numerical = MathTex(
                r"\approx 9.13",
                font_size=40,
                color=GREEN
            )
            numerical.next_to(final_calc, DOWN, buff=0.3)
            self.play(FadeIn(numerical, scale=1.2))
        
        # Clear and show final answer prominently
        self.play(
            *[FadeOut(mob) for mob in [square, circle, circle_calc, square_calc, final_calc]]
        )
        
        with self.voiceover(text="And that's your answer! Isn't geometry beautiful?") as tracker:
            answer_title = Text("Answer", 
                              font_size=52, color=GOLD, weight=BOLD)
            answer_title.to_edge(UP, buff=1)
            
            answer = MathTex(
                r"8\pi - 16 \approx 9.13",
                font_size=56,
                color=YELLOW
            )
            answer.move_to(ORIGIN)
            
            self.play(Write(answer_title))
            self.play(FadeIn(answer, scale=1.3))
            self.play(numerical.animate.move_to(DOWN * 1.5))
        
        self.wait(1)
        self.play(*[FadeOut(mob) for mob in self.mobjects])


if __name__ == "__main__":
    print("="*70)
    print("Generating: Square Inside a Circle (geo_001)")
    print("="*70)
    print("\nThis will:")
    print("  1. Generate Edge TTS narration")
    print("  2. Create synchronized animations")
    print("  3. Render final video with audio")
    print("\nRender with:")
    print("  python -m manim -ql generate_geo_001.py SquareInCircle")
    print("="*70)
