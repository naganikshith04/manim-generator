"""
Auto-generated video: dsa_001 - What happens in the 100ms after you press a key?
Category: dsa
"""
from manim import *
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'src'))

from manim_voiceover import VoiceoverScene
from edge_tts_service import EdgeTTSService

config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920

class Video_dsa_001(VoiceoverScene):
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        # Hook
        with self.voiceover(text="Your keyboard interrupt journey from metal to screen") as tracker:
            title = Text("What happens in the 100ms after you press a key?", 
                        font_size=48, color=YELLOW, weight=BOLD, width=7)
            title.to_edge(UP, buff=1.5)
            self.play(Write(title), run_time=2)
        
        self.play(FadeOut(title))
        
        # Problem
        with self.voiceover(text="Your keyboard interrupt journey from metal to screen. Let's explore what happens in the 100ms after you press a key?.") as tracker:
            problem_title = Text("The Problem", 
                                font_size=42, color=BLUE, weight=BOLD)
            problem_title.to_edge(UP, buff=0.8)
            self.play(Write(problem_title))
            
            desc = Text("Visualize: keyboard matrix scan, interrupt signal, CPU pipeline pause, OS interr", 
                       font_size=32, color=WHITE, width=7)
            desc.move_to(ORIGIN)
            if desc.text:
                self.play(FadeIn(desc))
        
        self.play(*[FadeOut(mob) for mob in self.mobjects])
        
        # Solution
        with self.voiceover(text="Step 1: Keyboard matrix scan. Step 2: Interrupt signal. Step 3: Cpu pipeline pause.") as tracker:
            solution_title = Text("Solution", 
                                 font_size=42, color=GREEN, weight=BOLD)
            solution_title.to_edge(UP, buff=0.8)
            self.play(Write(solution_title))
            
            # Show steps
            step_group = VGroup()
            for i, step in enumerate(["Keyboard matrix scan.", "Interrupt signal.", "Cpu pipeline pause."][:3]):
                step_text = Text(f"{i+1}. " + step[:50], 
                               font_size=28, color=WHITE, width=7.5)
                step_text.move_to(UP * (1.5 - i * 1.0))
                step_group.add(step_text)
            
            self.play(FadeIn(step_group, lag_ratio=0.3))
        
        self.play(*[FadeOut(mob) for mob in self.mobjects])
        
        # Answer
        with self.voiceover(text="And here's the answer: Every keystroke triggers a hardware interrupt that literally pauses the CPU mid-instruction") as tracker:
            answer_title = Text("Answer", 
                              font_size=52, color=GOLD, weight=BOLD)
            answer_title.to_edge(UP, buff=1)
            
            answer_text = Text("Every keystroke triggers a hardware interrupt that literally pauses the CPU mid-instruction", 
                             font_size=40, color=YELLOW, width=7)
            answer_text.move_to(ORIGIN)
            
            self.play(Write(answer_title))
            self.play(FadeIn(answer_text, scale=1.3))
            self.wait(1)
        
        self.play(*[FadeOut(mob) for mob in self.mobjects])
