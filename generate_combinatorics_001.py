"""
Generate combinatorics problem combinatorics_001 with Edge TTS voiceover
Handshakes at a Party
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


class HandshakesParty(VoiceoverScene):
    """Combinatorics Problem: Handshakes at a Party"""
    
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # Setup Edge TTS
        service = EdgeTTSService(voice='en-US-AndrewNeural')
        self.set_speech_service(service)
        
        # SECTION 1: HOOK
        with self.voiceover(text="At a party of 10 people, how many handshakes happen?") as tracker:
            title = Text("Party Handshakes", 
                        font_size=52, color=YELLOW, weight=BOLD, width=7)
            title.to_edge(UP, buff=1.5)
            self.play(Write(title), run_time=2)
        
        self.play(FadeOut(title))
        
        # SECTION 2: PROBLEM SETUP
        with self.voiceover(text="Ten people at a party, everyone shakes hands with everyone. How many handshakes total?") as tracker:
            # Show 10 people as dots in a circle
            people = []
            num_people = 10
            radius = 2.5
            
            for i in range(num_people):
                angle = i * 2 * PI / num_people - PI/2
                person = Dot(
                    np.array([radius * np.cos(angle), radius * np.sin(angle), 0]),
                    color=BLUE,
                    radius=0.15
                )
                people.append(person)
            
            people_group = VGroup(*people)
            self.play(Create(people_group), run_time=2)
            
            question = Text("Total handshakes = ?", font_size=44, color=YELLOW)
            question.move_to(ORIGIN)
            self.play(Write(question))
        
        self.wait(1)
        
        # SECTION 3: SOLUTION
        with self.voiceover(text="First instinct: each person shakes 9 hands, so 10 times 9 equals 90.") as tracker:
            self.play(FadeOut(question))
            
            calc1_text = Text("First thought...", font_size=36, color=WHITE)
            calc1_text.move_to(UP * 1.5)
            self.play(Write(calc1_text))
            
            calc1 = MathTex(r"10 \times 9 = 90", font_size=48, color=BLUE)
            calc1.move_to(UP * 0.5)
            self.play(Write(calc1))
        
        with self.voiceover(text="But hold on! We've counted every handshake twice—once for each person involved.") as tracker:
            # Show visualization of double counting
            person1 = people[0]
            person2 = people[3]
            
            handshake_line = Line(
                person1.get_center(),
                person2.get_center(),
                color=YELLOW,
                stroke_width=4
            )
            self.play(Create(handshake_line))
            
            # Show it's counted twice
            count_text = Text("Counted TWICE!", font_size=36, color=RED, weight=BOLD)
            count_text.move_to(DOWN * 0.5)
            self.play(Write(count_text))
            
            arrow1 = Arrow(person1.get_center() + UP*0.3, handshake_line.get_center(), 
                          color=RED, buff=0.1, stroke_width=3)
            arrow2 = Arrow(person2.get_center() + DOWN*0.3, handshake_line.get_center(), 
                          color=RED, buff=0.1, stroke_width=3)
            self.play(Create(arrow1), Create(arrow2))
        
        with self.voiceover(text="Divide by two, and we get 45 handshakes. The formula? N times N minus one, divided by two.") as tracker:
            # Clear extras
            self.play(*[FadeOut(mob) for mob in [handshake_line, count_text, arrow1, arrow2, 
                                                 calc1_text, calc1]])
            
            correction = Text("Correction:", font_size=40, color=GOLD)
            correction.move_to(UP * 1.5)
            self.play(Write(correction))
            
            calc2 = MathTex(r"\frac{90}{2} = 45", font_size=52, color=GREEN)
            calc2.move_to(UP * 0.5)
            self.play(Write(calc2))
            
            # Show the general formula
            formula_text = Text("General Formula:", font_size=36, color=WHITE)
            formula_text.move_to(DOWN * 0.8)
            self.play(Write(formula_text))
            
            formula = MathTex(
                r"\text{Handshakes} = \frac{n(n-1)}{2}",
                font_size=48,
                color=YELLOW
            )
            formula.next_to(formula_text, DOWN, buff=0.4)
            self.play(Write(formula))
        
        with self.voiceover(text="This is combinations in action!") as tracker:
            # Draw all handshake lines quickly
            lines = []
            for i in range(len(people)):
                for j in range(i+1, len(people)):
                    line = Line(
                        people[i].get_center(),
                        people[j].get_center(),
                        color=YELLOW,
                        stroke_width=1,
                        stroke_opacity=0.3
                    )
                    lines.append(line)
            
            self.play(*[Create(line) for line in lines], run_time=2)
        
        # Final answer screen
        self.play(*[FadeOut(mob) for mob in self.mobjects])
        
        with self.voiceover(text="Forty-five handshakes! Math makes party planning easier.") as tracker:
            answer_title = Text("Answer", font_size=52, color=GOLD, weight=BOLD)
            answer_title.to_edge(UP, buff=1)
            
            answer = Text("45 handshakes", font_size=60, color=GREEN, weight=BOLD)
            answer.move_to(ORIGIN)
            
            formula_reminder = MathTex(
                r"\frac{10 \times 9}{2} = 45",
                font_size=48,
                color=YELLOW
            )
            formula_reminder.move_to(DOWN * 1.5)
            
            self.play(Write(answer_title))
            self.play(FadeIn(answer, scale=1.3))
            self.play(Write(formula_reminder))
        
        self.wait(2)
        self.play(*[FadeOut(mob) for mob in self.mobjects])


if __name__ == "__main__":
    print("="*70)
    print("Generating: Handshakes at a Party (combinatorics_001)")
    print("="*70)
