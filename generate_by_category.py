#!/usr/bin/env python3
"""
Generate videos by category with Edge TTS narration
Replacement for: generate_supervised.py --category X
"""
import json
import sys
import subprocess
from pathlib import Path

def generate_by_category(category, count=5, quality='ql'):
    """
    Generate videos for a specific category
    
    Args:
        category: Category name (geometry, probability, algebra, etc.)
        count: Number of videos to generate
        quality: Quality (ql=low, qm=medium, qh=high)
    """
    
    # Load problems
    with open('data/problems.json') as f:
        problems = json.load(f)
    
    # Filter by category
    category_problems = [p for p in problems if p.get('category') == category]
    
    if not category_problems:
        print(f"❌ No problems found for category: {category}")
        print(f"Available categories:")
        categories = sorted(set(p.get('category') for p in problems))
        for cat in categories:
            count = len([p for p in problems if p.get('category') == cat])
            print(f"  - {cat:20} ({count} problems)")
        return
    
    # Select problems
    selected = category_problems[:count]
    
    print(f"{"="*70}")
    print(f"Generating {len(selected)} {category} videos with Edge TTS")
    print(f"{"="*70}\n")
    
    for i, problem in enumerate(selected, 1):
        pid = problem['id']
        title = problem['title']
        
        print(f"[{i}/{len(selected)}] {pid} - {title}")
        
        # Create script from template
        script_file = f"generated_{pid}.py"
        create_script_from_problem(problem, script_file)
        
        # Render
        class_name = f"Video_{pid.replace('-', '_')}"
        cmd = f"python -m manim -{quality} {script_file} {class_name}"
        
        print(f"  Rendering...")
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"  ✅ SUCCESS\n")
        else:
            print(f"  ❌ FAILED")
            print(f"  Error: {result.stderr[-200:]}\n")
    
    print(f"\n{"="*70}")
    print(f"Generated {len(selected)} videos")
    print(f"{"="*70}")
    print(f"\nVideos saved to:")
    for problem in selected:
        pid = problem['id'].replace('-', '_')
        print(f"  media/videos/generated_{problem['id']}/1920p15/Video_{pid}.mp4")


def create_script_from_problem(problem, output_file):
    """Create a Manim script with VoiceoverScene from problem data"""
    
    pid = problem['id'].replace('-', '_')
    
    # Get narration text
    hook = problem.get('hook', problem['title'])
    problem_text = problem.get('problem_statement', '')[:200]
    
    # Get solution steps
    steps = problem.get('solution_steps', [])[:3]
    if steps:
        solution_text = " ".join([f"Step {i+1}: {s}" for i, s in enumerate(steps)])[:200]
    else:
        solution_text = "Let's work through the solution step by step."
    
    answer = problem.get('answer', '')[:100]
    
    script = f'''"""
Auto-generated video: {problem['id']} - {problem['title']}
Category: {problem.get('category', 'unknown')}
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

class Video_{pid}(VoiceoverScene):
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        # Hook
        with self.voiceover(text="{hook}") as tracker:
            title = Text("{problem['title']}", 
                        font_size=48, color=YELLOW, weight=BOLD, width=7)
            title.to_edge(UP, buff=1.5)
            self.play(Write(title), run_time=2)
        
        self.play(FadeOut(title))
        
        # Problem
        with self.voiceover(text="{problem_text}") as tracker:
            problem_title = Text("The Problem", 
                                font_size=42, color=BLUE, weight=BOLD)
            problem_title.to_edge(UP, buff=0.8)
            self.play(Write(problem_title))
            
            desc = Text("{problem.get('visual_description', '')[:80]}", 
                       font_size=32, color=WHITE, width=7)
            desc.move_to(ORIGIN)
            if desc.text:
                self.play(FadeIn(desc))
        
        self.play(*[FadeOut(mob) for mob in self.mobjects])
        
        # Solution
        with self.voiceover(text="{solution_text}") as tracker:
            solution_title = Text("Solution", 
                                 font_size=42, color=GREEN, weight=BOLD)
            solution_title.to_edge(UP, buff=0.8)
            self.play(Write(solution_title))
            
            # Show steps
            step_group = VGroup()
            for i, step in enumerate({json.dumps(steps)}[:3]):
                step_text = Text(f"{{i+1}}. " + step[:50], 
                               font_size=28, color=WHITE, width=7.5)
                step_text.move_to(UP * (1.5 - i * 1.0))
                step_group.add(step_text)
            
            self.play(FadeIn(step_group, lag_ratio=0.3))
        
        self.play(*[FadeOut(mob) for mob in self.mobjects])
        
        # Answer
        with self.voiceover(text="And here's the answer: {answer}") as tracker:
            answer_title = Text("Answer", 
                              font_size=52, color=GOLD, weight=BOLD)
            answer_title.to_edge(UP, buff=1)
            
            answer_text = Text("{answer}", 
                             font_size=40, color=YELLOW, width=7)
            answer_text.move_to(ORIGIN)
            
            self.play(Write(answer_title))
            self.play(FadeIn(answer_text, scale=1.3))
            self.wait(1)
        
        self.play(*[FadeOut(mob) for mob in self.mobjects])
'''
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(script)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Generate videos by category with Edge TTS narration"
    )
    parser.add_argument('--category', required=True,
                       help='Category (geometry, probability, algebra, etc.)')
    parser.add_argument('--count', type=int, default=5,
                       help='Number of videos to generate (default: 5)')
    parser.add_argument('--quality', choices=['ql', 'qm', 'qh'], default='ql',
                       help='Render quality: ql=low, qm=medium, qh=high')
    
    args = parser.parse_args()
    
    generate_by_category(args.category, args.count, args.quality)
