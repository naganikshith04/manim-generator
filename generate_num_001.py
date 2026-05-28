"""
Generate number theory problem num_001 with Edge TTS voiceover
The Missing Number Trick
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


class MissingNumberTrick(VoiceoverScene):
    """Number Theory Problem: The Missing Number Trick"""
    
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # Setup Edge TTS
        service = EdgeTTSService(voice='en-US-JennyNeural')
        self.set_speech_service(service)
        
        # SECTION 1: HOOK
        with self.voiceover(text="How can you find a missing number instantly? Watch this mental math trick!") as tracker:
            title = Text("The Missing Number", 
                        font_size=52, color=YELLOW, weight=BOLD, width=7)
            title.to_edge(UP, buff=1.5)
            self.play(Write(title), run_time=2)
        
        self.play(FadeOut(title))
        
        # SECTION 2: PROBLEM SETUP
        with self.voiceover(text="The numbers 1 through 100 are written down, but one number is erased. How can you instantly find which number is missing?") as tracker:
            # Show some numbers
            numbers_text = Text("1, 2, 3, ..., 98, 99, 100", font_size=40, color=BLUE)
            numbers_text.move_to(UP * 2)
            self.play(Write(numbers_text), run_time=2)
            
            # Show one disappearing
            missing_text = Text("One number disappears!", font_size=36, color=RED, weight=BOLD)
            missing_text.next_to(numbers_text, DOWN, buff=0.8)
            self.play(Write(missing_text))
            
            example = Text("1, 2, 3, ..., 48, [?], 50, ..., 100", font_size=36, color=WHITE)
            example.next_to(missing_text, DOWN, buff=0.6)
            self.play(Write(example))
        
        self.wait(1)
        
        # SECTION 3: SOLUTION
        with self.voiceover(text="Here's the secret: the sum of one to one hundred is always 5050.") as tracker:
            # Clear and show formula
            self.play(*[FadeOut(mob) for mob in [numbers_text, missing_text, example]])
            
            formula_title = Text("The Magic Formula", font_size=44, color=GOLD)
            formula_title.to_edge(UP, buff=1)
            self.play(Write(formula_title))
            
            formula = MathTex(
                r"\text{Sum} = \frac{n \times (n+1)}{2}",
                font_size=52,
                color=BLUE
            )
            formula.move_to(UP * 1)
            self.play(Write(formula))
        
        with self.voiceover(text="That equals 100 times 101, divided by 2, which is 5050.") as tracker:
            calculation = MathTex(
                r"= \frac{100 \times 101}{2} = 5050",
                font_size=48,
                color=GREEN
            )
            calculation.next_to(formula, DOWN, buff=0.6)
            self.play(Write(calculation))
            
            # Highlight 5050
            result_box = SurroundingRectangle(calculation, color=YELLOW, buff=0.2)
            self.play(Create(result_box))
        
        with self.voiceover(text="Just add up what you see, subtract from 5050, and boom! You've found your missing number.") as tracker:
            self.play(FadeOut(result_box))
            
            # Show the method
            method_title = Text("The Method", font_size=40, color=YELLOW)
            method_title.move_to(DOWN * 0.5)
            self.play(Write(method_title))
            
            step1 = Text("1. Add all visible numbers", font_size=32, color=WHITE)
            step1.next_to(method_title, DOWN, buff=0.5)
            self.play(Write(step1))
            
            step2 = Text("2. Subtract from 5050", font_size=32, color=WHITE)
            step2.next_to(step1, DOWN, buff=0.3)
            self.play(Write(step2))
            
            step3 = Text("3. That's your missing number!", font_size=32, color=GREEN, weight=BOLD)
            step3.next_to(step2, DOWN, buff=0.3)
            self.play(Write(step3))
        
        with self.voiceover(text="A mathematician's shortcut!") as tracker:
            # Example calculation
            self.play(*[FadeOut(mob) for mob in [formula_title, formula, calculation, 
                                                 method_title, step1, step2, step3]])
            
            example_title = Text("Example: Missing 49", font_size=44, color=GOLD)
            example_title.to_edge(UP, buff=1)
            self.play(Write(example_title))
            
            calc1 = MathTex(r"\text{Sum of visible} = 5001", font_size=40, color=WHITE)
            calc1.move_to(UP * 0.5)
            self.play(Write(calc1))
            
            calc2 = MathTex(r"5050 - 5001 = 49", font_size=44, color=YELLOW)
            calc2.next_to(calc1, DOWN, buff=0.6)
            self.play(Write(calc2))
            
            answer_text = Text("Missing number: 49!", font_size=48, color=GREEN, weight=BOLD)
            answer_text.move_to(DOWN * 2)
            self.play(FadeIn(answer_text, scale=1.3))
        
        self.wait(2)
        self.play(*[FadeOut(mob) for mob in self.mobjects])


if __name__ == "__main__":
    print("="*70)
    print("Generating: The Missing Number Trick (num_001)")
    print("="*70)
