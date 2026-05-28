"""
DEFAULT VIDEO TEMPLATE - Always use VoiceoverScene with Edge TTS
Copy this template for all new video generation
"""
from manim import *
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'src'))

from manim_voiceover import VoiceoverScene
from edge_tts_service import EdgeTTSService

# YouTube Shorts format
config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920


class VideoTemplate(VoiceoverScene):
    """
    ALWAYS extend VoiceoverScene, not Scene!
    This ensures audio narration is included.
    """
    
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # Setup Edge TTS service
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        # SECTION 1: HOOK (Title/Opening)
        with self.voiceover(text="Your hook text here") as tracker:
            title = Text("Video Title", 
                        font_size=48, color=YELLOW, weight=BOLD, width=7)
            title.to_edge(UP, buff=1.5)
            self.play(Write(title), run_time=2)
        
        self.play(FadeOut(title))
        
        # SECTION 2: PROBLEM
        with self.voiceover(text="Problem statement here") as tracker:
            problem_title = Text("The Problem", 
                                font_size=42, color=BLUE, weight=BOLD)
            problem_title.to_edge(UP, buff=0.8)
            self.play(Write(problem_title))
            
            # Add visual elements
            # Example: circle = Circle(radius=1, color=GREEN)
            # self.play(Create(circle))
        
        self.play(FadeOut(problem_title))
        
        # SECTION 3: SOLUTION
        with self.voiceover(text="Solution explanation here") as tracker:
            solution_title = Text("Solution", 
                                 font_size=42, color=GREEN, weight=BOLD)
            solution_title.to_edge(UP, buff=0.8)
            self.play(Write(solution_title))
            
            # Show solution steps
            # step1 = Text("Step 1...", font_size=32)
            # self.play(Write(step1))
        
        self.play(*[FadeOut(mob) for mob in self.mobjects])
        
        # SECTION 4: ANSWER
        with self.voiceover(text="Final answer and closing") as tracker:
            answer_title = Text("Answer", 
                              font_size=52, color=GOLD, weight=BOLD)
            answer_title.to_edge(UP, buff=1)
            
            answer = Text("Your answer here", 
                         font_size=40, color=YELLOW, width=7)
            answer.move_to(ORIGIN)
            
            self.play(Write(answer_title))
            self.play(FadeIn(answer, scale=1.3))
            self.wait(1)
        
        # Final fadeout
        self.play(*[FadeOut(mob) for mob in self.mobjects])


# Rendering instructions:
# manim -ql VIDEO_TEMPLATE.py VideoTemplate
