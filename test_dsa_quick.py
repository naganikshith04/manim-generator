"""
Quick DSA test - 3 simple scenes without dependencies
Can be rendered once manim is installed
"""

from manim import *

config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920

class DSATest1(Scene):
    """Test 1: Simple title card"""
    def construct(self):
        self.camera.background_color = "#0a0a0a"
        
        title = Text(
            "DSA Video Test #1\n\nPassword in RAM",
            font_size=56,
            color=YELLOW,
            weight=BOLD
        ).move_to(ORIGIN)
        
        self.play(Write(title), run_time=2)
        self.wait(2)
        self.play(FadeOut(title))


class DSATest2(Scene):
    """Test 2: Memory cells"""
    def construct(self):
        self.camera.background_color = "#0a0a0a"
        
        title = Text(
            "DSA Video Test #2\n\nCPU Branch Prediction",
            font_size=56,
            color=BLUE,
            weight=BOLD
        ).move_to(ORIGIN)
        
        self.play(Write(title), run_time=2)
        self.wait(2)
        self.play(FadeOut(title))


class DSATest3(Scene):
    """Test 3: Network packets"""
    def construct(self):
        self.camera.background_color = "#0a0a0a"
        
        title = Text(
            "DSA Video Test #3\n\nKeyboard Interrupt",
            font_size=56,
            color=GREEN,
            weight=BOLD
        ).move_to(ORIGIN)
        
        self.play(Write(title), run_time=2)
        self.wait(2)
        self.play(FadeOut(title))
