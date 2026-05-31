"""
DSA #004: The secret life of your password in RAM
Score: 8.4 (Top scorer!)

Concept: Deleting a password just forgets the address—the data sits in RAM until overwritten

Visual flow:
1. Hook: "Your password isn't as deleted as you think"
2. Show password stored in memory cells with addresses
3. Pointer to password
4. Delete operation → pointer disappears
5. Memory still contains password data (highlight in red)
6. Show memory dump recovering password
7. Proper deletion → overwrite with zeros
"""

from manim import *
import sys
from pathlib import Path

# Add manim_computing to path
sys.path.insert(0, str(Path(__file__).parent))

from manim_computing.memory import PasswordInRAM, MemoryCell

# Vertical format for YouTube Shorts (9:16)
config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920


class DSA004PasswordInRAM(Scene):
    """
    The secret life of your password in RAM
    
    Duration target: 70-75 seconds
    """
    
    def construct(self):
        # Dark background for tech aesthetic
        self.camera.background_color = "#0a0a0a"
        
        # ==================
        # 1. HOOK (5 sec)
        # ==================
        hook = Text(
            "The secret life of your\npassword in RAM",
            font_size=48,
            color=YELLOW,
            weight=BOLD
        ).to_edge(UP, buff=1.5)
        
        subhook = Text(
            "Why 'deleted' doesn't mean gone",
            font_size=28,
            color=GRAY
        ).next_to(hook, DOWN, buff=0.3)
        
        self.play(Write(hook), run_time=2)
        self.play(FadeIn(subhook), run_time=1)
        self.wait(2)
        
        # Clear hook
        self.play(
            FadeOut(hook, shift=UP),
            FadeOut(subhook, shift=UP)
        )
        
        # ==================
        # 2. SHOW PASSWORD IN MEMORY (8 sec)
        # ==================
        section_title = Text(
            "When you create a password:",
            font_size=32,
            color=BLUE
        ).to_edge(UP, buff=1)
        
        self.play(Write(section_title), run_time=1)
        
        # Create password in RAM
        password_viz = PasswordInRAM(
            password="Secret123",
            start_address=0x7FF0
        ).scale(0.7).move_to(ORIGIN)
        
        self.play(Create(password_viz), run_time=3)
        
        # Annotation
        annotation = Text(
            "Stored at memory address 0x7FF0",
            font_size=20,
            color=GREEN
        ).next_to(password_viz, DOWN, buff=0.5)
        
        self.play(FadeIn(annotation), run_time=1)
        self.wait(3)
        
        # ==================
        # 3. DELETE OPERATION (10 sec)
        # ==================
        self.play(FadeOut(annotation))
        
        delete_title = Text(
            "When you 'delete' the password:",
            font_size=32,
            color=ORANGE
        )
        Transform(section_title, delete_title)
        self.play(Transform(section_title, delete_title), run_time=1)
        
        # Show delete operation
        delete_annotation = Text(
            "password_ptr = NULL;  // Pointer deleted",
            font_size=24,
            font="Courier",
            color=RED
        ).next_to(password_viz, DOWN, buff=0.5)
        
        self.play(FadeIn(delete_annotation), run_time=1)
        self.wait(1)
        
        # Animate pointer deletion
        self.play(
            password_viz.animate_delete_pointer(),
            run_time=2
        )
        self.wait(2)
        
        # ==================
        # 4. DATA STILL EXISTS (12 sec)
        # ==================
        reveal_title = Text(
            "But the data is STILL in RAM:",
            font_size=32,
            color=RED
        )
        self.play(Transform(section_title, reveal_title), run_time=1)
        self.play(FadeOut(delete_annotation))
        
        # Highlight memory cells still containing data
        self.play(
            password_viz.show_data_still_exists(),
            run_time=2
        )
        
        warning = Text(
            "Anyone with memory access\ncan read your password!",
            font_size=24,
            color=RED,
            weight=BOLD
        ).next_to(password_viz, DOWN, buff=0.5)
        
        self.play(Write(warning), run_time=2)
        self.wait(3)
        
        # Show memory dump tool
        dump_label = Text(
            "Memory dump tools:",
            font_size=20,
            color=GRAY
        ).next_to(warning, DOWN, buff=0.3)
        
        dump_output = Text(
            "0x7FF0: 'S' 'e' 'c' 'r' 'e' 't' '1' '2' '3'",
            font_size=16,
            font="Courier",
            color=YELLOW
        ).next_to(dump_label, DOWN, buff=0.2)
        
        self.play(
            FadeIn(dump_label),
            FadeIn(dump_output),
            run_time=2
        )
        self.wait(2)
        
        # ==================
        # 5. PROPER DELETION (15 sec)
        # ==================
        self.play(
            FadeOut(warning),
            FadeOut(dump_label),
            FadeOut(dump_output)
        )
        
        solution_title = Text(
            "Proper deletion:",
            font_size=32,
            color=GREEN
        )
        self.play(Transform(section_title, solution_title), run_time=1)
        
        # Show overwrite code
        code = Text(
            "memset(password, 0, length);  // Overwrite!",
            font_size=24,
            font="Courier",
            color=GREEN
        ).next_to(password_viz, DOWN, buff=0.5)
        
        self.play(FadeIn(code), run_time=1)
        self.wait(1)
        
        # Animate overwriting memory
        self.play(
            password_viz.animate_overwrite("0"),
            run_time=3
        )
        
        success = Text(
            "✓ Password truly gone!",
            font_size=28,
            color=GREEN,
            weight=BOLD
        ).next_to(password_viz, DOWN, buff=1)
        
        self.play(Write(success), run_time=1)
        self.wait(3)
        
        # ==================
        # 6. KEY INSIGHT (10 sec)
        # ==================
        self.play(
            *[FadeOut(mob) for mob in [section_title, password_viz, code, success]]
        )
        
        # Final insight
        insight_box = Rectangle(
            width=8,
            height=3,
            color=YELLOW,
            fill_opacity=0.1,
            stroke_width=3
        ).move_to(ORIGIN)
        
        insight_text = Text(
            "Key Insight:",
            font_size=36,
            color=YELLOW,
            weight=BOLD
        ).move_to(insight_box.get_top() + DOWN * 0.5)
        
        insight_content = Text(
            "Deleting a password just\nforgets the address—\nthe actual data sits in RAM\nuntil overwritten",
            font_size=28,
            color=WHITE,
            line_spacing=1.2
        ).next_to(insight_text, DOWN, buff=0.4)
        
        self.play(Create(insight_box), run_time=1)
        self.play(Write(insight_text), run_time=1)
        self.play(FadeIn(insight_content), run_time=2)
        self.wait(4)
        
        # Fade out
        self.play(
            *[FadeOut(mob) for mob in [insight_box, insight_text, insight_content]],
            run_time=2
        )


# For rendering
if __name__ == "__main__":
    # This would be called by:
    # manim -pql dsa_004_password_in_ram.py DSA004PasswordInRAM
    pass
