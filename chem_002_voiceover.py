"""
Chemistry Video: The Graphene Atom Count (WITH AUDIO)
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

class GrapheneAtomCountVoiceover(VoiceoverScene):
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        # Hook
        with self.voiceover(text="Why does a 6-sided hexagon in graphene only count as 2 atoms?") as tracker:
            title = Text("The Graphene Atom Count", font_size=48, color=YELLOW, weight=BOLD, width=7)
            title.to_edge(UP, buff=1.5)
            self.play(Write(title), run_time=2)
        
        self.play(FadeOut(title))
        
        # Problem
        with self.voiceover(text="In a flat sheet of graphene (a honeycomb lattice of hexagons), every hexagon has 6 carbon atoms. But if you have 100 hexagons, why aren't there 600 atoms?") as tracker:
            problem_title = Text("The Problem", font_size=42, color=BLUE, weight=BOLD)
            problem_title.to_edge(UP, buff=0.8)
            self.play(Write(problem_title))
            
            # Show hexagon
            hexagon = RegularPolygon(n=6, radius=1.5, color=GREEN, stroke_width=4)
            hexagon.move_to(ORIGIN)
            self.play(Create(hexagon))
            
            # Show 6 atoms
            atoms = VGroup()
            for i in range(6):
                angle = i * PI / 3
                atom = Dot(hexagon.get_vertices()[i], color=RED, radius=0.15)
                atoms.add(atom)
            self.play(Create(atoms))
        
        self.play(FadeOut(problem_title))
        
        # Solution
        steps = ["Observe that each vertex (atom) is shared by 3 neighboring hexagons.", "Calculate: 6 atoms per hexagon divided by 3 sharing hexagons = 2 unique atoms per hexagon.", "For 100 hexagons, there are roughly 200 atoms (ignoring edges)."]
        solution_text = " ".join(steps[:2])
        
        with self.voiceover(text=solution_text) as tracker:
            solution_title = Text("Solution", font_size=42, color=GREEN, weight=BOLD)
            solution_title.to_edge(UP, buff=0.8)
            self.play(Write(solution_title))
            
            # Move hexagon to side
            self.play(
                hexagon.animate.scale(0.5).to_edge(LEFT),
                atoms.animate.scale(0.5).to_edge(LEFT)
            )
            
            # Show sharing explanation
            calc = Text("Each atom is shared by 3 hexagons", font_size=28, color=WHITE, width=7)
            calc.move_to(UP * 1 + RIGHT * 1.5)
            self.play(Write(calc))
            
            formula = MathTex(r"\frac{6 \text{ atoms}}{3 \text{ hexagons}} = 2 \text{ atoms/hexagon}", font_size=32)
            formula.move_to(RIGHT * 1.5)
            self.play(Write(formula))
        
        self.play(FadeOut(solution_title), FadeOut(hexagon), FadeOut(atoms), FadeOut(calc), FadeOut(formula))
        
        # Answer
        with self.voiceover(text="So 100 hexagons have only 200 atoms, not 600! The key is atom sharing in the honeycomb lattice.") as tracker:
            answer_title = Text("Answer", font_size=52, color=GOLD, weight=BOLD)
            answer_title.to_edge(UP, buff=1)
            
            answer = MathTex(r"100 \times 2 = 200 \text{ atoms}", font_size=48, color=YELLOW)
            answer.move_to(ORIGIN)
            
            self.play(Write(answer_title))
            self.play(FadeIn(answer, scale=1.3))
            self.wait(1)
        
        self.play(*[FadeOut(mob) for mob in self.mobjects])
