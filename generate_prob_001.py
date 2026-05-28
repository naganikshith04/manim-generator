"""
Generate probability problem prob_001 with Edge TTS voiceover
The Monty Hall Problem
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


class MontyHallProblem(VoiceoverScene):
    """Probability Problem: The Monty Hall Problem"""
    
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # Setup Edge TTS
        service = EdgeTTSService(voice='en-US-AndrewNeural')
        self.set_speech_service(service)
        
        # SECTION 1: HOOK
        with self.voiceover(text="Should you switch doors? This counterintuitive answer will surprise you!") as tracker:
            title = Text("The Monty Hall Problem", 
                        font_size=48, color=YELLOW, weight=BOLD, width=7)
            title.to_edge(UP, buff=1.5)
            self.play(Write(title), run_time=2)
        
        self.play(FadeOut(title))
        
        # SECTION 2: PROBLEM SETUP
        with self.voiceover(text="Three doors. One car. Two goats. You pick door one.") as tracker:
            # Draw three doors
            door1 = Rectangle(height=3, width=1.5, color=BLUE, fill_opacity=0.3, stroke_width=4)
            door2 = Rectangle(height=3, width=1.5, color=BLUE, fill_opacity=0.3, stroke_width=4)
            door3 = Rectangle(height=3, width=1.5, color=BLUE, fill_opacity=0.3, stroke_width=4)
            
            door1.move_to(LEFT * 3)
            door2.move_to(ORIGIN)
            door3.move_to(RIGHT * 3)
            
            label1 = Text("1", font_size=48, color=WHITE).move_to(door1.get_center())
            label2 = Text("2", font_size=48, color=WHITE).move_to(door2.get_center())
            label3 = Text("3", font_size=48, color=WHITE).move_to(door3.get_center())
            
            doors = VGroup(door1, door2, door3, label1, label2, label3)
            self.play(Create(doors), run_time=2)
            
            # Highlight door 1 as chosen
            choice_arrow = Arrow(start=DOWN*3, end=door1.get_bottom(), color=YELLOW, buff=0.2, stroke_width=6)
            choice_text = Text("Your Choice", font_size=32, color=YELLOW)
            choice_text.next_to(choice_arrow, DOWN)
            self.play(Create(choice_arrow), Write(choice_text))
        
        with self.voiceover(text="The host reveals a goat behind door three. Should you switch?") as tracker:
            # Host reveals door 3
            goat_emoji = Text("🐐", font_size=80).move_to(door3.get_center())
            self.play(
                door3.animate.set_fill(RED, opacity=0.5),
                FadeOut(label3),
                FadeIn(goat_emoji, scale=0.5)
            )
        
        self.wait(1)
        
        # SECTION 3: SOLUTION
        with self.voiceover(text="Your intuition says it doesn't matter, but math says otherwise! When you first picked, you had only a one in three chance.") as tracker:
            # Clear and show probability tree
            self.play(*[FadeOut(mob) for mob in [doors, choice_arrow, choice_text, goat_emoji]])
            
            initial_prob = Text("Initial Probability", font_size=40, color=YELLOW)
            initial_prob.to_edge(UP, buff=1)
            self.play(Write(initial_prob))
            
            prob_door1 = MathTex(r"P(\text{Door 1}) = \frac{1}{3}", font_size=40, color=GREEN)
            prob_door1.move_to(UP * 1)
            self.play(Write(prob_door1))
        
        with self.voiceover(text="That means there's a two in three chance the car is behind another door. When the host reveals a goat, that two-thirds probability concentrates on door two.") as tracker:
            prob_other = MathTex(r"P(\text{Other doors}) = \frac{2}{3}", font_size=40, color=BLUE)
            prob_other.next_to(prob_door1, DOWN, buff=0.5)
            self.play(Write(prob_other))
            
            self.wait(0.5)
            
            # Show concentration
            concentrate_text = Text("After door 3 opens:", font_size=36, color=WHITE)
            concentrate_text.next_to(prob_other, DOWN, buff=0.8)
            self.play(Write(concentrate_text))
            
            new_prob = MathTex(r"P(\text{Door 2}) = \frac{2}{3}", font_size=44, color=RED)
            new_prob.next_to(concentrate_text, DOWN, buff=0.5)
            self.play(Write(new_prob))
        
        with self.voiceover(text="So switching doubles your chances! Always switch!") as tracker:
            # Clear and show final answer
            self.play(*[FadeOut(mob) for mob in [initial_prob, prob_door1, prob_other, concentrate_text, new_prob]])
            
            answer_title = Text("The Answer", font_size=52, color=GOLD, weight=BOLD)
            answer_title.to_edge(UP, buff=1)
            
            answer = Text("ALWAYS SWITCH!", font_size=56, color=GREEN, weight=BOLD)
            answer.move_to(ORIGIN)
            
            answer_detail = Text("Switching = 2/3 chance", font_size=40, color=YELLOW)
            answer_detail.next_to(answer, DOWN, buff=0.5)
            
            answer_detail2 = Text("Staying = 1/3 chance", font_size=40, color=RED)
            answer_detail2.next_to(answer_detail, DOWN, buff=0.3)
            
            self.play(Write(answer_title))
            self.play(FadeIn(answer, scale=1.3))
            self.play(Write(answer_detail), Write(answer_detail2))
        
        self.wait(1)
        self.play(*[FadeOut(mob) for mob in self.mobjects])


if __name__ == "__main__":
    print("="*70)
    print("Generating: The Monty Hall Problem (prob_001)")
    print("="*70)
