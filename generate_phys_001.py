"""
Generate physics problem phys_001 with Edge TTS voiceover
The Fastest Path Illusion (Brachistochrone)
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


class FastestPath(VoiceoverScene):
    """Physics Problem: The Fastest Path (Brachistochrone)"""
    
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # Setup Edge TTS
        service = EdgeTTSService(voice='en-US-GuyNeural')
        self.set_speech_service(service)
        
        # SECTION 1: HOOK
        with self.voiceover(text="What's the fastest path from point A to point B? It's not what you think!") as tracker:
            title = Text("The Fastest Path", 
                        font_size=52, color=YELLOW, weight=BOLD, width=7)
            title.to_edge(UP, buff=1.5)
            self.play(Write(title), run_time=2)
        
        self.play(FadeOut(title))
        
        # SECTION 2: PROBLEM SETUP
        with self.voiceover(text="A ball needs to roll from point A to point B. Which path is fastest: straight line or curved?") as tracker:
            # Define points
            point_a = Dot(LEFT * 3 + UP * 2, color=GREEN, radius=0.15)
            point_b = Dot(RIGHT * 3 + DOWN * 2, color=RED, radius=0.15)
            
            label_a = Text("A", font_size=40, color=GREEN).next_to(point_a, LEFT)
            label_b = Text("B", font_size=40, color=RED).next_to(point_b, RIGHT)
            
            self.play(Create(point_a), Create(point_b), Write(label_a), Write(label_b))
        
        with self.voiceover(text="Let's compare three paths: a straight line, a steep drop, and a mysterious curve.") as tracker:
            # Path 1: Straight line
            path1 = Line(point_a.get_center(), point_b.get_center(), color=BLUE, stroke_width=4)
            path1_label = Text("Straight", font_size=28, color=BLUE)
            path1_label.next_to(path1, UP, buff=0.3)
            
            # Path 2: Steep then flat (using VMobject for path)
            path2 = VMobject(color=ORANGE, stroke_width=4)
            mid_point = LEFT * 3 + DOWN * 1.5
            path2.set_points_as_corners([point_a.get_center(), mid_point, point_b.get_center()])
            path2_label = Text("Steep Drop", font_size=28, color=ORANGE)
            path2_label.move_to(LEFT * 3 + ORIGIN)
            
            # Path 3: Brachistochrone (cycloid approximation)
            path3 = ParametricFunction(
                lambda t: np.array([
                    -3 + 6*t,
                    2 - 4*t - 2*np.sin(2*PI*t),
                    0
                ]),
                t_range=[0, 1],
                color=YELLOW,
                stroke_width=4
            )
            path3_label = Text("Curved", font_size=28, color=YELLOW)
            path3_label.next_to(path3, DOWN, buff=0.3)
            
            self.play(Create(path1), Write(path1_label), run_time=1)
            self.wait(0.3)
            self.play(Create(path2), Write(path2_label), run_time=1)
            self.wait(0.3)
            self.play(Create(path3), Write(path3_label), run_time=1)
        
        self.wait(1)
        
        # SECTION 3: SOLUTION
        with self.voiceover(text="The curved path wins! It's called the brachistochrone curve. The ball drops fast early to build speed, making up for the longer distance.") as tracker:
            # Animate balls racing
            ball1 = Dot(point_a.get_center(), color=BLUE, radius=0.12)
            ball2 = Dot(point_a.get_center(), color=ORANGE, radius=0.12)
            ball3 = Dot(point_a.get_center(), color=YELLOW, radius=0.12)
            
            self.play(
                MoveAlongPath(ball1, path1, rate_func=linear, run_time=3),
                MoveAlongPath(ball2, path2, rate_func=rush_into, run_time=2.5),
                MoveAlongPath(ball3, path3, rate_func=smooth, run_time=2)
            )
        
        with self.voiceover(text="This counterintuitive principle was discovered by Johann Bernoulli in 1696. Physics beats intuition!") as tracker:
            # Clear and highlight the winner
            self.play(
                *[FadeOut(mob) for mob in [path1, path2, ball1, ball2, ball3, 
                                          path1_label, path2_label, point_a, point_b, label_a, label_b]]
            )
            
            # Show the winner prominently
            winner_path = path3.copy()
            winner_path.scale(1.2).move_to(ORIGIN)
            self.play(Create(winner_path), run_time=2)
            
            winner_text = Text("FASTEST PATH", font_size=48, color=GOLD, weight=BOLD)
            winner_text.to_edge(UP, buff=1)
            self.play(Write(winner_text))
            
            explanation = Text("Brachistochrone Curve", font_size=36, color=YELLOW)
            explanation.to_edge(DOWN, buff=2)
            self.play(Write(explanation))
            
            detail = Text("Gravity + Geometry = Speed!", font_size=32, color=WHITE)
            detail.next_to(explanation, DOWN, buff=0.3)
            self.play(Write(detail))
        
        self.wait(2)
        self.play(*[FadeOut(mob) for mob in self.mobjects])


if __name__ == "__main__":
    print("="*70)
    print("Generating: The Fastest Path (phys_001)")
    print("="*70)
