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
from src.richness_gate import TOPIC_HINTS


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
REQUIRED CAPABILITIES FOR THIS TOPIC — MANDATORY
═══════════════════════════════════════════════════════════════
Topic '{category}' requires visual explanation, not text narration.
You MUST use at least ONE of these APIs inside self.play() calls:
  {capability_hint}

These are not suggestions. Scripts that use only Text/MathTex + FadeIn/FadeOut
will be REJECTED by the AST gate before rendering.
If a capability is unfamiliar: use it anyway — a working simple usage scores
far better than a polished Text-only slideshow.
═══════════════════════════════════════════════════════════════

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

7b. VERTICAL FORMAT LAYOUT CONVENTIONS (9×16 is NOT 16×9 — your defaults are wrong)
   This is a 1080×1920 portrait frame.  Manim's defaults assume landscape.
   Follow these rules to avoid overlaps in the narrow vertical space:

   STACKING: use VGroup(...).arrange(DOWN, buff=0.4) as default — never stack
             manually with absolute .shift() or .move_to() magic numbers
   AXES:     always set explicit x_length and y_length — e.g. Axes(x_range=...,
             x_length=6, y_length=4) — default landscape sizes overflow the frame
   EQUATIONS: always .to_edge(UP, buff=0.5) first; place the visual object below
   ONE WIDE OBJECT AT A TIME: FadeOut() all previous beat objects before placing
             a wide element (Axes, Graph, BarChart) — do NOT layer them
   GRAPHS / BARCHARTS: scale to x_length≤6.5, y_length≤4.5 max
   BETWEEN BEATS: self.play(FadeOut(*self.mobjects)) to clear the stage
             before each new concept section

7d. Graph / DiGraph LAYOUT RULES (DSA / tree / network topics)
   VALID layouts only — anything else raises ValueError at render:
     "spring"          — default, works for any graph (use this when unsure)
     "circular"        — nodes in a circle
     "kamada_kawai"    — force-directed, visually balanced
     "tree"            — hierarchical; REQUIRES root_vertex= kwarg
     "partite"         — bipartite/k-partite; REQUIRES partitions= kwarg
     "random"          — random positions
     "shell"           — concentric circles

   ❌ BANNED layouts: "linear", "hierarchical", "layered", "grid", "dot"
      (these do NOT exist in Manim and will crash at render)

   Tree example:
     g = Graph([0,1,2,3], [(0,1),(0,2),(1,3)],
               layout="tree", root_vertex=0,
               layout_scale=2.5)

   Safe default for DSA:
     g = Graph(vertices, edges, layout="spring", layout_scale=2.5)

7c. 3D SCENES — USE WHEN YOUR TOPIC BENEFITS FROM DEPTH/ROTATION
   When to use 3D: point clouds, vector spaces, surfaces, network embeddings,
   PCA/dimensionality reduction, physics fields, 3D geometry.
   When NOT to use 3D: equations, bar charts, simple graphs, text-heavy content.

   MANDATORY RULES if you use ANY 3D element:
   ① Class must be ThreeDScene, NOT Scene:
        class MathShort_xyz(ThreeDScene):
   ② Set camera angle at the start of construct():
        self.set_camera_orientation(phi=70*DEGREES, theta=-50*DEGREES)
   ③ ALL Text/MathTex must be fixed in frame BEFORE self.play():
        label = Text("...")\n        label.to_edge(UP, buff=0.5)\n        self.add_fixed_in_frame_mobjects(label)\n        self.play(FadeIn(label))
   ④ NEVER use LaggedStartMap with a VGroup of 3D objects. Use instead:
        self.play(LaggedStart(*[GrowFromCenter(d) for d in dots], lag_ratio=0.05))
   ⑤ Keep ThreeDAxes compact for portrait — max x_length=4.5, y_length=4.5, z_length=3.0
   ⑥ Camera rotation (optional, looks great):
        self.begin_ambient_camera_rotation(rate=0.2)
        self.wait(4)
        self.stop_ambient_camera_rotation()
   ⑦ To show 2D content after 3D (e.g. a final BarChart), flatten camera:
        self.set_camera_orientation(phi=0, theta=-90*DEGREES)

   WORKING 3D SNIPPET — copy-adapt this pattern:
   ─────────────────────────────────────────────
   class MathShort_example(ThreeDScene):
       def construct(self):
           self.camera.background_color = "#0f0f0f"
           title = Text("My 3D Scene", font_size=44, color=YELLOW)
           title.to_edge(UP, buff=0.5)
           self.add_fixed_in_frame_mobjects(title)
           self.play(Write(title))

           self.set_camera_orientation(phi=70*DEGREES, theta=-50*DEGREES)
           axes = ThreeDAxes(x_range=[-3,3,1], y_range=[-3,3,1], z_range=[-2,2,1],
                             x_length=4.5, y_length=4.5, z_length=3.0, tips=False)
           axes.shift(DOWN*0.5)
           self.play(Create(axes))

           dots = VGroup(*[
               Dot3D(point=axes.c2p(x, y, z), radius=0.06, color=BLUE)
               for x, y, z in [(1,1,0.5), (-1,0.5,1), (0,-1,0.3)]
           ])
           self.play(LaggedStart(*[GrowFromCenter(d) for d in dots], lag_ratio=0.1))

           pc = Arrow3D(start=axes.c2p(-1.5,-1,0), end=axes.c2p(1.5,1,0),
                        color=RED, thickness=0.025)
           self.play(Create(pc))
           self.begin_ambient_camera_rotation(rate=0.2)
           self.wait(3)
           self.stop_ambient_camera_rotation()
   ─────────────────────────────────────────────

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

        # Build capability hint from topic hints map
        category = problem.get("category", "math")
        hint_label, hint_apis = TOPIC_HINTS.get(
            category.lower(),
            ("Axes / Graph / TransformMatchingTex / BarChart / ValueTracker",
             ["Axes", "Graph", "TransformMatchingTex"])
        )
        capability_hint = f"{', '.join(hint_apis)}  — {hint_label}"

        prompt = VISUAL_ONLY_PROMPT.format(
            problem_id=problem["id"],
            title=problem.get("title", ""),
            category=category,
            hook=problem.get("hook", ""),
            problem_statement=problem.get("problem_statement", ""),
            solution=solution,
            answer=problem.get("answer", ""),
            visual_elements=visual_elements,
            duration=duration,
            end1=end1,
            capability_hint=capability_hint,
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

    def fix(
        self,
        problem: dict,
        duration: float,
        failed_code: str,
        error_msg: str,
        prev_rich_apis: set,
    ) -> str:
        """
        Revision call: fix a render/richness error WITHOUT simplifying visuals.

        The prompt is verifiable: it names the exact rich APIs that were present
        and forbids dropping any of them.  The caller should run richness_gate.diff
        after receiving the fix to confirm compliance.
        """
        rich_list = ", ".join(sorted(prev_rich_apis)) if prev_rich_apis else "none yet"

        # NOTE on semantics: prev_rich_apis is PRESERVE-THESE, not a capability
        # requirement.  It lists APIs already present in the failing code that the
        # repair must keep (≥ the same set).  The attempt-1 prompt uses a different
        # list (TOPIC_HINTS) with "at least ONE of" semantics — that's intentional.
        # Both enforce ≥1 rich API in self.play(); they differ in *which* list they
        # reference.  Do not unify them — they serve different purposes.
        fix_prompt = f"""You are fixing a Manim script that failed.

═══════════════════════════════════════════════════════
FAILING SCRIPT:
═══════════════════════════════════════════════════════
{failed_code}

═══════════════════════════════════════════════════════
ERROR / REJECTION REASON:
═══════════════════════════════════════════════════════
{error_msg}

Note on REPAIR INSTRUCTIONS above: Expected/Observed fields are ground truth —
the judge saw the rendered frames, trust them. The Suggested: code fix is a
vision model guessing at code it cannot fully see — verify it against the
actual code before applying. If a suggested variable name doesn't exist or
the fix would break timing, ignore the suggestion and fix the spatial issue
another way. Do not spend attempts chasing a hallucinated variable.

═══════════════════════════════════════════════════════
VISUAL COMPLEXITY CONTRACT — READ BEFORE TOUCHING ANYTHING
═══════════════════════════════════════════════════════
The failing script already uses these rich Manim APIs inside self.play(): [{rich_list}]

These are PRESERVE-THESE — your fix must keep at least one of them animated
(inside self.play() or attached as an updater).  The bar is ≥1 from this list,
same as the original generation requirement.

You may NOT:
  ❌ Replace Axes, Graph, Transform*, updaters, or 3D elements with Text/MathTex
  ❌ Remove rich elements and substitute plain narration text to make the error go away
  ❌ Drop every item from [{rich_list}] — at least one must remain animated

You MAY:
  ✅ Fix the exact line(s) causing the error
  ✅ Adjust arguments/parameters of the broken rich element
  ✅ Swap one rich API for a *different* rich API if the broken one is genuinely
     incompatible with this problem

If the error is *inside* a rich element (e.g. TransformMatchingTex submobject
mismatch, Graph layout KeyError), FIX THAT ELEMENT — do not delete it.

Graph layout fix: VALID layouts are spring, circular, kamada_kawai, tree (needs root_vertex=), partite (needs partitions=), random, shell.
❌ "linear", "hierarchical", "layered", "grid" do NOT exist — replace with "spring" or "tree".

Your fixed code must contain at least one of [{rich_list}] inside self.play()
or as an updater (≥1, same bar as attempt 1).

═══════════════════════════════════════════════════════
VIDEO SPECS (unchanged)
═══════════════════════════════════════════════════════
- Problem ID : {problem["id"]}
- Duration   : {duration:.1f}s
- Format     : 9×16 vertical, 1080×1920
- Background : dark (#0f0f0f / BLACK)
- Scene class: MathShort_{problem["id"]}

Output ONLY valid Python code. No explanation, no markdown fences.
"""

        response = self.client.invoke_model(
            modelId=self.model_id,
            body=__import__("json").dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 4096,
                "messages": [{"role": "user", "content": fix_prompt}],
            }),
            contentType="application/json",
            accept="application/json",
        )

        import json as _json
        body = _json.loads(response["body"].read())
        raw  = body["content"][0]["text"].strip()

        raw = raw.replace("\r\n", "\n").replace("\r", "\n")
        raw = __import__("re").sub(r"^```python\s*\n", "", raw)
        raw = __import__("re").sub(r"^```\s*\n",       "", raw)
        raw = __import__("re").sub(r"\n```\s*$",       "", raw)
        raw = "\n".join(
            line for line in raw.split("\n")
            if line.strip() not in ("```python", "```", "~~~python", "~~~")
        )
        return raw.strip()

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
