"""
Code Generator V2 - Claude Bedrock generates VISUAL-ONLY Manim code.
No VoiceoverScene, no text narration overlays, no audio embedding.
Pure math visuals timed to audio duration.
"""
import re
import sys
from pathlib import Path
from typing import Dict, Optional

import boto3
import json

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import settings


VISUAL_ONLY_PROMPT = """You are an expert Manim Community animation developer.
Generate a complete, working Manim script for a YouTube Shorts math video.

PROBLEM:
- Title: {title}
- Category: {category}
- Hook: {hook}
- Statement: {problem_statement}
- Solution steps: {solution}
- Answer: {answer}
- Visual elements suggested: {visual_elements}

VIDEO SPECS:
- Format: 9×16 vertical (YouTube Shorts) — 1080×1920
- Target duration: {duration:.1f} seconds total
- Background: dark (#0f0f0f or BLACK)

═══════════════════════════════════════════════════════════════
CRITICAL RULES — FOLLOW EXACTLY OR THE VIDEO WILL BE REJECTED
═══════════════════════════════════════════════════════════════

1. VISUAL ONLY — NO NARRATION TEXT
   ❌ BANNED: Text("Let me explain..."), Text("So the answer is...")
   ❌ BANNED: any sentence-like narration in Text() or Tex()
   ✅ ALLOWED: MathTex(r"\\pi r^2"), Text("= 25π cm²"), short math labels only
   ✅ ALLOWED: Title card at the start (problem title, ≤ 5 words)
   ✅ ALLOWED: Short answer reveal at the end ("Area = 25π")

2. SCENE CLASS NAME
   Must be: MathShort_{problem_id}
   Extends: Scene (NOT VoiceoverScene)

3. VERTICAL FORMAT — TOP OF FILE
   config.frame_width = 9
   config.frame_height = 16
   config.pixel_width = 1080
   config.pixel_height = 1920

4. TIMING — MUST FILL {duration:.1f} SECONDS
   - Spread animations across the full duration with self.wait() calls
   - Each self.wait(N) counts as N seconds
   - Total of all animation run_times + self.wait() calls ≈ {duration:.1f}s

5. NO AUDIO — do NOT call self.add_sound() anywhere

6. LAYOUT SAFETY (9×16 frame)
   - CRITICAL: keep ALL visual elements within y > -2.5 (top 65% of frame)
   - The bottom 35% (y < -2.5) is reserved for subtitles + YouTube UI overlay
   - Keep x within [-3.5, 3.5]
   - Use .scale() to keep equations readable but inside frame
   - Never stack more than 4 objects vertically
   - Use .to_edge(UP) / .shift(UP*N) to push content toward the top half

7. COLORS — use these for visual clarity
   YELLOW / GOLD = hook/title
   BLUE = problem setup
   GREEN = solution steps
   RED / ORANGE = key insight
   WHITE = equations/labels

8. STRUCTURE (approximate timing for {duration:.1f}s video)
   - 0-8s:   Hook — title card, eye-catching opening animation
   - 8-25s:  Problem setup — animate the scenario visually
   - 25-{end1:.0f}s: Solution — show the math step by step
   - {end1:.0f}-{duration:.1f}s: Answer reveal — big bold answer, hold

═══════════════════════════════════════════════════════════════

Output ONLY valid Python code. No explanation, no markdown fences.
"""


class CodeGeneratorV2:
    """Generate visual-only Manim code via Claude Bedrock."""

    def __init__(self):
        self.model_id = getattr(
            settings, "BEDROCK_MODEL_ID",
            "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
        )
        self.client = boto3.client("bedrock-runtime", region_name=settings.AWS_REGION)

    def generate(self, problem: Dict, duration: float) -> str:
        """
        Generate visual-only Manim code.

        Args:
            problem:  Problem dict (must have id, title, category, etc.)
            duration: Audio duration in seconds — video must match this

        Returns:
            Python source code string
        """
        solution = problem.get("solution_outline") or problem.get("solution_steps", [])
        if isinstance(solution, list):
            solution = "\n   ".join(f"- {s}" for s in solution)

        visual_elements = problem.get("visual_elements", [])
        if isinstance(visual_elements, list):
            visual_elements = ", ".join(visual_elements) or "geometric shapes, equations"

        end1 = duration * 0.75  # solution section starts at 75% mark

        prompt = VISUAL_ONLY_PROMPT.format(
            problem_id=problem["id"],
            title=problem.get("title", ""),
            category=problem.get("category", "math"),
            hook=problem.get("hook", ""),
            problem_statement=problem.get("problem_statement", ""),
            solution=solution,
            answer=problem.get("answer", ""),
            visual_elements=visual_elements,
            duration=duration,
            end1=end1,
        )

        response = self.client.invoke_model(
            modelId=self.model_id,
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 4096,
                "messages": [{"role": "user", "content": prompt}],
            }),
            contentType="application/json",
            accept="application/json",
        )

        body = json.loads(response["body"].read())
        raw = body["content"][0]["text"].strip()

        # Strip markdown fences if Claude wrapped it
        # Normalize line endings first to avoid CRLF issues on Windows
        raw = raw.replace("\r\n", "\n").replace("\r", "\n")
        raw = re.sub(r"^```python\s*\n", "", raw)
        raw = re.sub(r"^```\s*\n",       "", raw)
        raw = re.sub(r"\n```\s*$",       "", raw)
        # Remove any remaining standalone fence lines anywhere in the code
        raw = "\n".join(
            line for line in raw.split("\n")
            if line.strip() not in ("```python", "```", "~~~python", "~~~")
        )

        raw = raw.strip()

        # Auto-inject missing stdlib imports that Claude sometimes omits
        missing_imports = []
        if re.search(r'\brandom\.', raw) and 'import random' not in raw:
            missing_imports.append('import random')
        if re.search(r'\bmath\.', raw) and 'import math' not in raw:
            missing_imports.append('import math')

        if missing_imports:
            # Insert after 'from manim import *' line
            lines = raw.split("\n")
            insert_at = next(
                (i + 1 for i, l in enumerate(lines) if l.strip().startswith('from manim') or l.strip().startswith('import manim')),
                1
            )
            for imp in reversed(missing_imports):
                lines.insert(insert_at, imp)
            raw = "\n".join(lines)

        return raw

    @staticmethod
    def extract_class_name(code: str, problem_id: str) -> str:
        """Extract the Scene class name from generated code."""
        match = re.search(r"class\s+(MathShort_\w+)\s*\(", code)
        if match:
            return match.group(1)
        # Fallback: look for any Scene subclass
        match = re.search(r"class\s+(\w+)\s*\(\s*Scene\s*\)", code)
        if match:
            return match.group(1)
        return f"MathShort_{problem_id}"


# Quick smoke test (doesn't actually call Bedrock)
if __name__ == "__main__":
    problem = {
        "id": "geo_napkin_001",
        "title": "The Napkin Ring Paradox",
        "category": "geometry",
        "hook": "Two rings, different sizes, same volume",
        "problem_statement": "Drill through spheres of different sizes. Same ring height = same volume.",
        "solution_outline": ["Volume = π·h³/6", "R and r cancel out"],
        "answer": "Volume = π·h³/6 regardless of sphere size",
        "visual_elements": ["two concentric circles", "right triangle", "formula reveal"],
    }
    gen = CodeGeneratorV2()
    code = gen.generate(problem, duration=52.0)
    print(code[:500])
    print("...")
    print(f"Class: {gen.extract_class_name(code, problem['id'])}")
