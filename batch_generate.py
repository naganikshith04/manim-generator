"""
Batch generate 5 category videos with Edge TTS
"""
import json
import subprocess
from pathlib import Path

# Problem IDs to generate
problems_to_generate = [
    'prob_001',        # Probability - Monty Hall
    'algebra_001',     # Algebra - Sum Equals Product
    'phys_001',        # Physics - Fastest Path
    'num_001',         # Number Theory - Missing Number
    'combinatorics_001' # Combinatorics - Handshakes
]

# Load problems
with open('data/problems.json') as f:
    all_problems = json.load(f)

# Find selected problems
problems = []
for pid in problems_to_generate:
    for p in all_problems:
        if p['id'] == pid:
            problems.append(p)
            break

print("="*70)
print(f"BATCH GENERATING {len(problems)} VIDEOS")
print("="*70)

for i, problem in enumerate(problems, 1):
    print(f"\n[{i}/{len(problems)}] {problem['id']} - {problem['title']}")
    print(f"Category: {problem['category']}")
    
    # Create individual script file
    script_file = f"generate_{problem['id']}.py"
    
    # Generate script content
    narration_script = problem.get('narration_script', '')
    if not narration_script:
        # Fallback narration from problem statement
        narration_script = f"{problem.get('problem_statement', '')} {problem.get('answer', '')}"
    
    script_content = f'''"""
Auto-generated video for {problem['id']}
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

class Video_{problem['id'].replace('-', '_')}(VoiceoverScene):
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        service = EdgeTTSService(voice='female_us')
        self.set_speech_service(service)
        
        # Title
        with self.voiceover(text="{problem.get('hook', problem['title'])}") as tracker:
            title = Text("{problem['title']}", font_size=48, color=YELLOW, weight=BOLD, width=7)
            title.to_edge(UP, buff=1.5)
            self.play(Write(title), run_time=2)
        
        self.play(FadeOut(title))
        
        # Problem
        with self.voiceover(text="{problem.get('problem_statement', '')[:200]}") as tracker:
            problem_text = Text("The Problem", font_size=42, color=BLUE, weight=BOLD)
            problem_text.to_edge(UP, buff=0.8)
            self.play(Write(problem_text))
            
            desc = Text("{problem.get('visual_description', '')[:100]}", 
                       font_size=32, color=WHITE, width=7)
            desc.move_to(ORIGIN)
            self.play(FadeIn(desc))
        
        self.play(FadeOut(problem_text), FadeOut(desc))
        
        # Solution hint
        solution_steps = {json.dumps(problem.get('solution_steps', [])[:3])}
        if solution_steps and len(solution_steps[0]) > 0:
            solution_text = " ".join(solution_steps[:2])[:150]
        else:
            solution_text = "Let's work through the solution step by step."
            
        with self.voiceover(text=solution_text) as tracker:
            solution_title = Text("Solution", font_size=42, color=GREEN, weight=BOLD)
            solution_title.to_edge(UP, buff=0.8)
            self.play(Write(solution_title))
            
            # Show steps
            for i, step in enumerate(solution_steps[:3]):
                step_text = Text(f"{{i+1}}. " + step[:50], font_size=28, color=WHITE, width=7.5)
                step_text.move_to(UP * (1.5 - i * 1.0))
                self.play(FadeIn(step_text), run_time=0.5)
                self.wait(0.3)
        
        self.play(*[FadeOut(mob) for mob in self.mobjects])
        
        # Answer
        with self.voiceover(text="And here's the answer: {problem.get('answer', '')[:100]}") as tracker:
            answer_title = Text("Answer", font_size=52, color=GOLD, weight=BOLD)
            answer_title.to_edge(UP, buff=1)
            
            answer = Text("{problem.get('answer', '')[:80]}", 
                         font_size=40, color=YELLOW, width=7)
            answer.move_to(ORIGIN)
            
            self.play(Write(answer_title))
            self.play(FadeIn(answer, scale=1.3))
            self.wait(1)
        
        self.play(*[FadeOut(mob) for mob in self.mobjects])
'''
    
    with open(script_file, 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print(f"  Created: {script_file}")
    
    # Render
    class_name = f"Video_{problem['id'].replace('-', '_')}"
    cmd = f'./venv/Scripts/python.exe -m manim -ql {script_file} {class_name}'
    
    print(f"  Rendering...")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"  ✓ SUCCESS")
    else:
        print(f"  ✗ FAILED")
        print(result.stderr[-500:] if len(result.stderr) > 500 else result.stderr)

print("\n" + "="*70)
print("BATCH GENERATION COMPLETE")
print("="*70)
print("\nOutputs:")
for problem in problems:
    pid = problem['id'].replace('-', '_')
    video_path = f"media/videos/generate_{problem['id']}/1920p15/Video_{pid}.mp4"
    print(f"  {problem['id']:20} : {video_path}")
