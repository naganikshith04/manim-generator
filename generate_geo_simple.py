"""
Simple geometry video WITHOUT voiceover first (just test rendering)
"""
from manim import *

config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920

class SquareInCircleSimple(Scene):
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # Title
        title = Text("Square Inside Circle", font_size=48, color=YELLOW, weight=BOLD)
        title.to_edge(UP, buff=1)
        self.play(Write(title), run_time=1.5)
        self.wait(0.5)
        self.play(FadeOut(title))
        
        # Problem statement
        problem = Text("Side length = 4", font_size=40, color=BLUE)
        problem.to_edge(UP, buff=0.8)
        self.play(Write(problem))
        
        # Square
        square = Square(side_length=3, color=GREEN, stroke_width=5)
        square.move_to(ORIGIN)
        self.play(Create(square), run_time=1.5)
        
        # Circle
        circle = Circle(radius=3 * 0.707, color=BLUE, stroke_width=5)
        circle.move_to(ORIGIN)
        self.play(Create(circle), run_time=1.5)
        
        # Side label
        side_label = MathTex("4", font_size=36)
        side_label.next_to(square, RIGHT, buff=0.3)
        self.play(Write(side_label))
        self.wait(1)
        
        # Diagonal
        diagonal = Line(square.get_corner(DL), square.get_corner(UR), color=YELLOW, stroke_width=4)
        self.play(Create(diagonal))
        diagonal_label = MathTex(r"d = 4\sqrt{2}", font_size=36, color=YELLOW)
        diagonal_label.next_to(diagonal, UP, buff=0.2)
        self.play(Write(diagonal_label))
        self.wait(1.5)
        
        # Move shapes aside
        self.play(
            FadeOut(side_label), FadeOut(diagonal), FadeOut(diagonal_label),
            square.animate.scale(0.6).to_edge(LEFT),
            circle.animate.scale(0.6).to_edge(LEFT)
        )
        
        # Calculations
        calc1 = MathTex(r"A_{circle} = 8\pi", font_size=36)
        calc1.move_to(UP * 1.5 + RIGHT * 2)
        self.play(Write(calc1))
        
        calc2 = MathTex(r"A_{square} = 16", font_size=36)
        calc2.move_to(UP * 0.5 + RIGHT * 2)
        self.play(Write(calc2))
        
        final = MathTex(r"A_{diff} = 8\pi - 16", font_size=40, color=YELLOW)
        final.move_to(DOWN * 0.5 + RIGHT * 2)
        self.play(Write(final))
        
        result = MathTex(r"\approx 9.13", font_size=44, color=GREEN)
        result.next_to(final, DOWN, buff=0.3)
        self.play(FadeIn(result, scale=1.2))
        self.wait(2)
        
        # Final answer
        self.play(*[FadeOut(m) for m in [square, circle, calc1, calc2, final, problem]])
        
        answer_title = Text("Answer", font_size=52, color=GOLD, weight=BOLD)
        answer_title.to_edge(UP, buff=1)
        answer = MathTex(r"8\pi - 16 \approx 9.13", font_size=56, color=YELLOW)
        answer.move_to(ORIGIN)
        
        self.play(Write(answer_title))
        self.play(FadeIn(answer, scale=1.3))
        self.play(result.animate.move_to(DOWN * 1.5))
        self.wait(2)
        
        self.play(*[FadeOut(mob) for mob in self.mobjects])
