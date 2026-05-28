"""
Generate algebra problem algebra_001 with Edge TTS voiceover
The Sum Equals Product Puzzle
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


class SumEqualsProduct(VoiceoverScene):
    """Algebra Problem: The Sum Equals Product Puzzle"""
    
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # Setup Edge TTS
        service = EdgeTTSService(voice='en-US-JennyNeural')
        self.set_speech_service(service)
        
        # SECTION 1: HOOK
        with self.voiceover(text="Two numbers where addition equals multiplication?!") as tracker:
            title = Text("Sum Equals Product", 
                        font_size=52, color=YELLOW, weight=BOLD, width=7)
            title.to_edge(UP, buff=1.5)
            self.play(Write(title), run_time=2)
        
        self.play(FadeOut(title))
        
        # SECTION 2: PROBLEM SETUP
        with self.voiceover(text="Can you find two numbers where adding them equals multiplying them?") as tracker:
            problem = MathTex(r"x + y = x \times y", font_size=60, color=BLUE)
            problem.move_to(UP * 2)
            self.play(Write(problem), run_time=2)
            
            question = Text("Find x and y", font_size=40, color=WHITE)
            question.next_to(problem, DOWN, buff=0.8)
            self.play(Write(question))
        
        self.wait(1)
        
        # SECTION 3: SOLUTION
        with self.voiceover(text="Let's call them x and y. We need x plus y equals x times y.") as tracker:
            self.play(FadeOut(question))
            
        with self.voiceover(text="Rearrange to get x-y minus x minus y equals zero.") as tracker:
            step1 = MathTex(r"xy - x - y = 0", font_size=48, color=GREEN)
            step1.move_to(ORIGIN)
            self.play(TransformMatchingTex(problem.copy(), step1))
        
        with self.voiceover(text="Now here's the trick: add one to both sides and factor!") as tracker:
            step2 = MathTex(r"xy - x - y + 1 = 1", font_size=48, color=GREEN)
            step2.move_to(ORIGIN)
            self.play(TransformMatchingTex(step1, step2))
            
            self.wait(0.5)
            
            step3 = MathTex(r"(x-1)(y-1) = 1", font_size=52, color=YELLOW)
            step3.move_to(ORIGIN)
            self.play(TransformMatchingTex(step2, step3))
        
        with self.voiceover(text="We get x minus one times y minus one equals one. The only solution? Two and two!") as tracker:
            self.wait(0.5)
            
            solution = MathTex(r"x = 2, \quad y = 2", font_size=56, color=RED)
            solution.move_to(DOWN * 1.5)
            self.play(Write(solution))
        
        with self.voiceover(text="Two plus two equals four, and two times two also equals four. Beautiful symmetry!") as tracker:
            # Clear and show verification
            self.play(*[FadeOut(mob) for mob in [problem, step3, solution]])
            
            verify_title = Text("Verification", font_size=44, color=GOLD)
            verify_title.to_edge(UP, buff=1)
            self.play(Write(verify_title))
            
            addition = MathTex(r"2 + 2 = 4", font_size=52, color=GREEN)
            addition.move_to(UP * 0.5)
            self.play(Write(addition))
            
            multiplication = MathTex(r"2 \times 2 = 4", font_size=52, color=GREEN)
            multiplication.move_to(DOWN * 0.5)
            self.play(Write(multiplication))
            
            checkmark = Text("✓", font_size=80, color=YELLOW)
            checkmark.move_to(DOWN * 2)
            self.play(FadeIn(checkmark, scale=2))
        
        # Final answer screen
        self.play(*[FadeOut(mob) for mob in self.mobjects])
        
        with self.voiceover(text="And that's the magic of algebra!") as tracker:
            answer_title = Text("Answer", font_size=52, color=GOLD, weight=BOLD)
            answer_title.to_edge(UP, buff=1)
            
            answer = MathTex(r"2 + 2 = 2 \times 2 = 4", font_size=56, color=YELLOW)
            answer.move_to(ORIGIN)
            
            self.play(Write(answer_title))
            self.play(FadeIn(answer, scale=1.3))
        
        self.wait(1)
        self.play(*[FadeOut(mob) for mob in self.mobjects])


if __name__ == "__main__":
    print("="*70)
    print("Generating: The Sum Equals Product Puzzle (algebra_001)")
    print("="*70)
