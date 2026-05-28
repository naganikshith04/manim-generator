from manim import *

config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920

class GrapheneAtomCount(Scene):
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # SECTION 1: HOOK (0-6 seconds)
        title = Text("The Graphene Atom Count", font_size=48, color=YELLOW, weight=BOLD, width=7)
        title.to_edge(UP, buff=0.8)
        
        hook = Text("Why does a 6-sided hexagon\nin graphene only count as 2 atoms?", 
                   font_size=38, color=YELLOW, width=7, line_spacing=1.3)
        hook.move_to(ORIGIN)
        
        self.play(Write(title), run_time=1.5)
        self.wait(0.5)
        self.play(FadeIn(hook), run_time=1.5)
        self.wait(2.5)
        self.play(FadeOut(title), FadeOut(hook), run_time=1)
        
        # SECTION 2: PROBLEM STATEMENT (6-12 seconds)
        problem_title = Text("The Problem", font_size=44, color=BLUE, weight=BOLD, width=6)
        problem_title.to_edge(UP, buff=0.8)
        
        problem_text = VGroup(
            Text("Every hexagon has 6 carbon atoms", font_size=36, color=WHITE, width=7),
            Text("But 100 hexagons ≠ 600 atoms", font_size=36, color=RED, width=7),
            Text("Why?", font_size=40, color=YELLOW, weight=BOLD)
        ).arrange(DOWN, buff=0.6)
        problem_text.move_to(ORIGIN)
        
        self.play(Write(problem_title), run_time=1)
        self.play(Write(problem_text[0]), run_time=1.5)
        self.wait(0.5)
        self.play(Write(problem_text[1]), run_time=1.5)
        self.wait(0.5)
        self.play(Write(problem_text[2]), run_time=1)
        self.wait(1)
        self.play(FadeOut(problem_title), FadeOut(problem_text), run_time=1)
        
        # SECTION 3: VISUALIZATION (12-24 seconds)
        viz_title = Text("The Honeycomb Lattice", font_size=44, color=GREEN, weight=BOLD, width=7)
        viz_title.to_edge(UP, buff=0.8)
        
        self.play(Write(viz_title), run_time=1)
        
        # Create honeycomb lattice
        hex_radius = 0.55
        honeycomb = VGroup()
        
        # Create a 4x4 grid of hexagons for better visualization
        positions = []
        for row in range(4):
            for col in range(4):
                x = col * hex_radius * 1.73
                if row % 2 == 1:
                    x += hex_radius * 0.865
                y = row * hex_radius * 1.5
                positions.append([x - 2.6, y - 3.5, 0])
        
        for pos in positions:
            hexagon = RegularPolygon(n=6, radius=hex_radius, color=BLUE, stroke_width=2)
            hexagon.move_to(pos)
            
            # Create vertices (atoms) as dots
            vertices = VGroup()
            for i in range(6):
                angle = i * PI / 3
                vertex_pos = hexagon.get_center() + hex_radius * np.array([np.cos(angle), np.sin(angle), 0])
                vertex = Dot(vertex_pos, color=YELLOW, radius=0.06)
                vertices.add(vertex)
            
            honeycomb.add(VGroup(hexagon, vertices))
        
        self.play(Create(honeycomb), run_time=3, lag_ratio=0.05)
        self.wait(1)
        
        # Highlight center hexagon
        center_hex = honeycomb[6][0]
        center_vertices = honeycomb[6][1]
        
        highlight = center_hex.copy().set_color(GREEN).set_stroke(width=5)
        
        count_label = Text("6 atoms", font_size=32, color=GREEN, weight=BOLD)
        count_label.next_to(center_hex, RIGHT, buff=0.5)
        
        self.play(Create(highlight), run_time=1)
        self.play(Indicate(center_vertices, scale_factor=1.5), run_time=1.5)
        self.play(Write(count_label), run_time=1)
        self.wait(1.5)
        
        self.play(FadeOut(viz_title), FadeOut(count_label), FadeOut(highlight), run_time=1)
        
        # SECTION 4: THE PROBLEM (24-30 seconds)
        problem_calc = Text("6 atoms × 100 hexagons = 600 atoms?", font_size=36, color=RED, weight=BOLD)
        problem_calc.to_edge(UP, buff=1)
        
        wrong_mark = Text("✗ WRONG!", font_size=48, color=RED, weight=BOLD)
        wrong_mark.move_to(UP * 0.5)
        
        self.play(Write(problem_calc), run_time=1.5)
        self.wait(1)
        self.play(Write(wrong_mark), Flash(wrong_mark, color=RED, flash_radius=1.5), run_time=1.5)
        self.wait(1.5)
        self.play(FadeOut(problem_calc), FadeOut(wrong_mark), run_time=1)
        
        # SECTION 5: THE SOLUTION (30-42 seconds)
        solution_title = Text("The Secret: Atoms are SHARED!", font_size=42, color=YELLOW, weight=BOLD, width=7)
        solution_title.to_edge(UP, buff=0.8)
        
        self.play(Write(solution_title), run_time=1.5)
        self.wait(0.5)
        
        # Highlight a single vertex and show 3 hexagons sharing it
        shared_vertex = center_vertices[0]
        vertex_highlight = Circle(radius=0.15, color=RED, stroke_width=5).move_to(shared_vertex.get_center())
        
        # Find three adjacent hexagons
        adjacent_indices = [6, 2, 5]  # center, top-left, left
        hex_highlights = VGroup()
        for idx in adjacent_indices:
            hex_highlight = honeycomb[idx][0].copy().set_color(ORANGE).set_stroke(width=4)
            hex_highlights.add(hex_highlight)
        
        sharing_label = Text("1 atom shared by 3 hexagons", font_size=32, color=ORANGE, weight=BOLD, width=7)
        sharing_label.to_edge(DOWN, buff=1.5)
        
        self.play(Create(vertex_highlight), run_time=1)
        self.wait(0.5)
        self.play(Create(hex_highlights), run_time=1.5, lag_ratio=0.2)
        self.play(Write(sharing_label), run_time=1.5)
        self.wait(2)
        
        self.play(
            FadeOut(honeycomb),
            FadeOut(vertex_highlight),
            FadeOut(hex_highlights),
            FadeOut(sharing_label),
            FadeOut(solution_title),
            run_time=1
        )
        
        # SECTION 6: THE CALCULATION (42-50 seconds)
        calc_title = Text("The Math", font_size=44, color=BLUE, weight=BOLD)
        calc_title.to_edge(UP, buff=0.8)
        
        calculation = VGroup(
            Text("6 atoms per hexagon", font_size=36, color=WHITE),
            Text("÷", font_size=40, color=YELLOW),
            Text("3 hexagons per atom", font_size=36, color=WHITE),
            Text("=", font_size=40, color=GREEN),
            Text("2 atoms per hexagon", font_size=40, color=GREEN, weight=BOLD)
        ).arrange(DOWN, buff=0.5)
        calculation.move_to(ORIGIN)
        
        self.play(Write(calc_title), run_time=1)
        for line in calculation:
            self.play(Write(line), run_time=1)
            self.wait(0.3)
        
        self.wait(2)
        self.play(FadeOut(calc_title), FadeOut(calculation), run_time=1)
        
        # SECTION 7: FINAL ANSWER (50-58 seconds)
        final_title = Text("The Answer", font_size=48, color=GREEN, weight=BOLD)
        final_title.to_edge(UP, buff=0.8)
        
        final_answer = VGroup(
            Text("For 100 hexagons:", font_size=40, color=WHITE),
            Text("100 × 2 = 200 atoms", font_size=48, color=GREEN, weight=BOLD),
            Text("(not 600!)", font_size=36, color=RED, slant=ITALIC)
        ).arrange(DOWN, buff=0.6)
        final_answer.move_to(ORIGIN)
        
        self.play(Write(final_title), run_time=1)
        self.play(Write(final_answer[0]), run_time=1)
        self.play(Write(final_answer[1]), Flash(final_answer[1], color=GREEN, flash_radius=2), run_time=2)
        self.play(Write(final_answer[2]), run_time=1)
        
        self.wait(2)
        
        # Fade out
        self.play(
            FadeOut(final_title),
            FadeOut(final_answer),
            run_time=1.5
        )
        self.wait(0.5)
