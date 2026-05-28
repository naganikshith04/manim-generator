"""
Test manim-voiceover with Edge TTS
Demonstrates automatic audio-animation synchronization

Usage:
    source venv/bin/activate
    manim -pql test_manim_voiceover.py TestEdgeTTS
"""
from manim import *
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

try:
    from manim_voiceover import VoiceoverScene
    from edge_tts_service import EdgeTTSService
    VOICEOVER_AVAILABLE = True
except ImportError:
    VOICEOVER_AVAILABLE = False
    print("Install: pip install manim-voiceover")
    # Fallback to regular Scene
    VoiceoverScene = Scene


# Configure for YouTube Shorts format
config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920


class TestEdgeTTS(VoiceoverScene):
    """Test Edge TTS with manim-voiceover automatic sync"""
    
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        if not VOICEOVER_AVAILABLE:
            # Fallback for testing without voiceover
            text = Text("Install manim-voiceover first", font_size=36)
            self.play(Write(text))
            self.wait(2)
            return
        
        # Set up Edge TTS service
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        # Test 1: Simple narration with auto-sync
        with self.voiceover(text="Welcome to automated audio synchronization") as tracker:
            title = Text("Manim + Edge TTS", font_size=48, color=YELLOW)
            title.to_edge(UP, buff=1)
            self.play(Write(title))
            # Audio automatically syncs!
        
        self.play(FadeOut(title))
        
        # Test 2: Multi-part narration
        with self.voiceover(text="Here's a simple geometry problem") as tracker:
            subtitle = Text("Geometry Example", font_size=40, color=BLUE)
            subtitle.move_to(UP * 2)
            self.play(FadeIn(subtitle))
        
        # Test 3: Synchronized animations
        with self.voiceover(text="Watch as we create a square and calculate its area") as tracker:
            square = Square(side_length=2, color=GREEN)
            square.move_to(ORIGIN)
            self.play(Create(square))
            
            # Add area label
            area_text = MathTex("A = s^2", font_size=36)
            area_text.next_to(square, DOWN, buff=0.5)
            self.play(Write(area_text))
        
        # Test 4: Final result
        with self.voiceover(text="The area is 4 square units. Isn't that elegant?") as tracker:
            result = MathTex("A = 4", font_size=48, color=YELLOW)
            result.move_to(DOWN * 2)
            self.play(FadeIn(result, scale=1.5))
        
        # Hold final frame
        self.wait(1)
        
        # Fade out
        self.play(*[FadeOut(mob) for mob in self.mobjects])


class TestSectioned(VoiceoverScene):
    """
    Test section-based narration with manim-voiceover
    Simulates the hook/problem/solution/answer structure
    """
    
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        if not VOICEOVER_AVAILABLE:
            text = Text("Install manim-voiceover first", font_size=36)
            self.play(Write(text))
            self.wait(2)
            return
        
        # Set up service
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        # SECTION 1: HOOK
        with self.voiceover(text="Here's a fascinating geometry puzzle. The Circle and Square Mystery. Can you solve it?") as tracker:
            hook_title = Text("The Circle & Square", font_size=52, color=YELLOW, weight=BOLD)
            hook_title.to_edge(UP, buff=1.5)
            self.play(Write(hook_title), run_time=1.5)
            # Auto-waits for narration to complete!
        
        self.play(FadeOut(hook_title))
        
        # SECTION 2: PROBLEM
        with self.voiceover(text="A square with side length 4 is inscribed in a circle. What's the area between them? Let's work through this step by step.") as tracker:
            problem_title = Text("The Problem", font_size=48, color=BLUE, weight=BOLD)
            problem_title.to_edge(UP, buff=0.8)
            self.play(Write(problem_title))
            
            # Show shapes
            square = Square(side_length=2, color=GREEN, stroke_width=4)
            circle = Circle(radius=1.414, color=BLUE, stroke_width=4)  # sqrt(2) * 2 / 2
            shapes = VGroup(square, circle)
            shapes.move_to(ORIGIN)
            
            self.play(Create(square), Create(circle))
        
        self.play(FadeOut(problem_title))
        
        # SECTION 3: SOLUTION
        with self.voiceover(text="Let's solve this step by step. First, the square has area 16. Next, the circle's radius is 2 root 2, giving area 8 pi. Then, we subtract to find the difference. And that gives us our answer.") as tracker:
            solution_title = Text("Solution", font_size=48, color=GREEN, weight=BOLD)
            solution_title.to_edge(UP, buff=0.8)
            self.play(Write(solution_title))
            
            # Show calculations
            calc1 = MathTex("A_{square} = 4^2 = 16", font_size=36)
            calc1.move_to(UP * 1.5)
            self.play(Write(calc1))
            
            calc2 = MathTex(r"A_{circle} = \pi r^2 = \pi (2\sqrt{2})^2 = 8\pi", font_size=36)
            calc2.move_to(UP * 0.5)
            self.play(Write(calc2))
            
            calc3 = MathTex(r"A_{diff} = 8\pi - 16", font_size=36)
            calc3.move_to(DOWN * 0.5)
            self.play(Write(calc3))
        
        self.play(FadeOut(solution_title), FadeOut(calc1), FadeOut(calc2), FadeOut(calc3), FadeOut(shapes))
        
        # SECTION 4: ANSWER
        with self.voiceover(text="And here's the answer: 8 pi minus 16, which equals about 9.13 square units. An elegant mathematical result! Thanks for solving this with me!") as tracker:
            answer_title = Text("Answer", font_size=52, color=GOLD, weight=BOLD)
            answer_title.to_edge(UP, buff=1.0)
            self.play(Write(answer_title))
            
            answer = MathTex(r"8\pi - 16 \approx 9.13", font_size=56, color=YELLOW)
            answer.move_to(ORIGIN)
            self.play(FadeIn(answer, scale=1.3))
        
        self.wait(1)
        self.play(*[FadeOut(mob) for mob in self.mobjects])


class QuickTest(Scene):
    """Simple test without voiceover (for debugging)"""
    
    def construct(self):
        config.frame_width = 9
        config.frame_height = 16
        
        self.camera.background_color = "#1a1a1a"
        
        text = Text("Testing Manim Setup", font_size=48, color=YELLOW)
        self.play(Write(text))
        self.wait(2)
        self.play(FadeOut(text))


if __name__ == "__main__":
    print("="*70)
    print("Manim Voiceover Tests")
    print("="*70)
    print("\nAvailable scenes:")
    print("  1. TestEdgeTTS    - Basic Edge TTS test")
    print("  2. TestSectioned  - Full sectioned narration (hook/problem/solution/answer)")
    print("  3. QuickTest      - Simple test without voiceover")
    print("\nRender with:")
    print("  manim -pql test_manim_voiceover.py TestEdgeTTS")
    print("  manim -pql test_manim_voiceover.py TestSectioned")
    print("="*70)
