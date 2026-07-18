"""
Code Generator V3 — Mythos chain Stage 3.

Receives: problem + math dossier + shot list
Generates: complete executable Manim ThreeDScene script

Key upgrades vs V2:
- Always ThreeDScene (top-down stage pattern from cinematography.py)
- Imports cinematography.py helpers (headline, caption, zoom_to, etc.)
- Shot list → literal code: no freeform generation, just execution
- Formula parts split into MathTex multi-arg (addressable by part index)
- Color identity enforced per symbol throughout
"""
import json
import re
import sys
from pathlib import Path
from typing import Dict, Optional

import boto3

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import settings


CODE_GEN_PROMPT = """You are an expert Manim Community developer generating a
ThreeDScene Python script for a 60-second YouTube Short (9:16 portrait, 1080×1920).

You have been given a complete spec: math dossier + shot list.
Execute it LITERALLY. Every shot in the list becomes Manim code.

═══════════════════════════════════════════════════════════
PROBLEM
═══════════════════════════════════════════════════════════
ID       : {problem_id}
Title    : {title}
Category : {category}
Duration : {duration:.1f}s

═══════════════════════════════════════════════════════════
MATH DOSSIER
═══════════════════════════════════════════════════════════
{math_dossier}

═══════════════════════════════════════════════════════════
SHOT LIST (execute every beat in order)
═══════════════════════════════════════════════════════════
{shot_list}

═══════════════════════════════════════════════════════════
CINEMATOGRAPHY HELPERS (available — import and use freely)
═══════════════════════════════════════════════════════════
The file `src/mythos/cinematography.py` is on sys.path.
Import and use these helpers:

  from src.mythos.cinematography import (
      stage, headline, caption, clear_caption,
      zoom_to, pull_back, tilt_to_3d, return_to_stage, orbit,
      spotlight, unspotlight, term_tour,
      glow, glow_dot, starfield,
      INK, IVORY, CORAL, SKY, OLIVE, FOG, GOLD, EMBER,
  )

These helpers handle:
- stage(self)           → sets background + top-down camera
- headline(self, text)  → full-screen statement, then fades
- caption(self, text)   → lower-third fixed-in-frame caption
- zoom_to(self, mob)    → fly camera into a mobject
- pull_back(self)       → restore camera to overview
- tilt_to_3d(self)      → tilt camera for 3D set piece
- orbit(self, ...)      → ambient camera rotation
- term_tour(self, formula, stops) → walk formula term by term

═══════════════════════════════════════════════════════════
MANDATORY RULES
═══════════════════════════════════════════════════════════

1. SCENE CLASS
   class MythosShort_{problem_id}(ThreeDScene):
   First line of construct(): stage(self)

2. PORTRAIT CONFIG at top of file:
   config.frame_width = 9
   config.frame_height = 16
   config.pixel_width = 1080
   config.pixel_height = 1920

3. FORMULAS — split into MathTex parts (NEVER monolithic string):
   # From dossier latex_parts: ["E", "=", "m", "c", "^2"]
   formula = MathTex("E", "=", "m", "c", "^2")
   # Address parts by index: formula[0] = "E", formula[2] = "m", etc.

4. COLOR IDENTITY — from dossier color_identity map:
   # Each symbol keeps its color for the whole video
   formula[0].set_color(CORAL)   # matter
   formula[2].set_color(OLIVE)   # mass

5. FIXED-IN-FRAME for ALL Text/MathTex in ThreeDScene:
   label = Text("...")
   self.add_fixed_in_frame_mobjects(label)
   self.play(FadeIn(label))

6. SAFE ZONE — keep content above y = -2.5:
   Content in top 65% only. Below -2.5 = subtitle/UI zone.

7. TIMING — spread across {duration:.1f}s total:
   Follow shot list seconds. Use self.wait() between beats.

8. CAMERA — move_camera() only (NEVER .animate on camera):
   self.move_camera(phi=60*DEGREES, theta=-45*DEGREES, run_time=1.8)
   OR use the helpers: tilt_to_3d(self), zoom_to(self, mob)

9. NO AUDIO — never call self.add_sound()

10. RICH APIS — use AT LEAST 2 from the problem category:
    Geometry: Axes, ParametricFunction, Surface, NumberPlane
    Algebra : ValueTracker, always_redraw, TransformMatchingTex
    CS/DSA  : Graph/DiGraph, BarChart, Table
    3D      : ThreeDAxes, Dot3D, Arrow3D, Surface
    Vectors : ArrowVectorField, always_redraw updaters
    DO NOT open with plain Text/FadeIn as first self.play()

11. STRUCTURE — follow shot list beats exactly. Map each shot verb:
    HEADLINE   → headline(self, text, hold=N)
    SHOW       → Create/Write/FadeIn the object
    ZOOM_IN    → zoom_to(self, mob, zoom=N)
    PULL_BACK  → pull_back(self)
    TERM_TOUR  → term_tour(self, formula, stops=[...])
    TILT_3D    → tilt_to_3d(self, phi=60*DEGREES)
    ORBIT      → orbit(self, rate=0.05, duration=N)
    RETURN_2D  → return_to_stage(self)
    CAPTION    → caption(self, text, hold=N)
    TRANSFORM  → self.play(Transform(a, b))
    BEAT       → self.wait(N)

═══════════════════════════════════════════════════════════
VERTICAL LAYOUT GUARD
═══════════════════════════════════════════════════════════
- Use VGroup().arrange(DOWN, buff=0.4) for stacking — never manual shift
- Axes: explicit x_length≤6.5, y_length≤4.5
- FadeOut all previous objects before placing a wide element
- Graph layout: "spring" | "circular" | "kamada_kawai" | "tree" | "random"
  (NEVER "linear", "hierarchical", "grid")
- ThreeDAxes: x_length≤4.5, y_length≤4.5, z_length≤3.0

═══════════════════════════════════════════════════════════

Output ONLY valid Python. No markdown. No explanation.
"""


class CodeGeneratorV3:
    """Mythos-chain code generator — takes math dossier + shot list."""

    def __init__(self):
        self.model_id = getattr(
            settings, "BEDROCK_MODEL_ID",
            "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
        )
        self.client = boto3.client("bedrock-runtime", region_name=settings.AWS_REGION)

    def generate(
        self,
        problem: Dict,
        duration: float,
        math_dossier: Dict,
        shot_list: Dict,
    ) -> str:
        prompt = CODE_GEN_PROMPT.format(
            problem_id=problem["id"],
            title=problem.get("title", ""),
            category=problem.get("category", "math"),
            duration=duration,
            math_dossier=json.dumps(math_dossier, indent=2),
            shot_list=json.dumps(shot_list.get("shots", []), indent=2),
        )

        response = self.client.invoke_model(
            modelId=self.model_id,
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 6144,
                "messages": [{"role": "user", "content": prompt}],
            }),
            contentType="application/json",
            accept="application/json",
        )

        body = json.loads(response["body"].read())
        raw = body["content"][0]["text"].strip()

        raw = raw.replace("\r\n", "\n").replace("\r", "\n")
        raw = re.sub(r"^```python\s*\n", "", raw)
        raw = re.sub(r"^```\s*\n", "", raw)
        raw = re.sub(r"\n```\s*$", "", raw)
        raw = "\n".join(
            line for line in raw.split("\n")
            if line.strip() not in ("```python", "```", "~~~python", "~~~")
        )
        raw = raw.strip()

        # Auto-inject missing stdlib imports
        for mod in ("random", "math", "numpy"):
            short = "np" if mod == "numpy" else mod
            pattern = rf'\b{short}\.' if mod == "numpy" else rf'\b{mod}\.'
            imp = f"import numpy as np" if mod == "numpy" else f"import {mod}"
            if re.search(pattern, raw) and imp not in raw:
                lines = raw.split("\n")
                insert_at = next(
                    (i + 1 for i, l in enumerate(lines)
                     if l.strip().startswith("from manim") or l.strip().startswith("import manim")),
                    1,
                )
                lines.insert(insert_at, imp)
                raw = "\n".join(lines)

        return raw

    def fix(
        self,
        problem: Dict,
        duration: float,
        failed_code: str,
        error_msg: str,
        math_dossier: Dict,
        shot_list: Dict,
    ) -> str:
        """Repair loop — fix render error without dropping rich APIs."""
        fix_prompt = f"""Fix this Manim ThreeDScene script that failed to render.

PROBLEM ID: {problem["id"]}
DURATION: {duration:.1f}s

═══ FAILING SCRIPT ═══
{failed_code}

═══ ERROR ═══
{error_msg}

═══ FIX RULES ═══
1. Fix ONLY the failing lines. Do not rewrite the whole script.
2. Preserve ALL rich API calls (Axes, Graph, ThreeDAxes, Surface,
   TransformMatchingTex, ValueTracker, etc.) — do not drop them.
3. Keep ThreeDScene + stage(self) + all cinematography helpers.
4. Fix camera: use move_camera() / set_camera_orientation() only.
   NEVER .animate on self.camera.
5. Fix fixed-in-frame: add_fixed_in_frame_mobjects() before self.play()
   for ALL Text/MathTex in ThreeDScene.
6. Graph layouts: "spring" | "circular" | "kamada_kawai" | "tree" | "random"
   NEVER "linear" / "hierarchical" / "grid" / "layered".

Output ONLY valid Python. No markdown. No explanation.
"""

        response = self.client.invoke_model(
            modelId=self.model_id,
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 6144,
                "messages": [{"role": "user", "content": fix_prompt}],
            }),
            contentType="application/json",
            accept="application/json",
        )

        body = json.loads(response["body"].read())
        raw = body["content"][0]["text"].strip()
        raw = raw.replace("\r\n", "\n").replace("\r", "\n")
        raw = re.sub(r"^```python\s*\n", "", raw)
        raw = re.sub(r"^```\s*\n", "", raw)
        raw = re.sub(r"\n```\s*$", "", raw)
        raw = "\n".join(
            line for line in raw.split("\n")
            if line.strip() not in ("```python", "```", "~~~python", "~~~")
        )
        return raw.strip()

    @staticmethod
    def extract_class_name(code: str, problem_id: str) -> str:
        match = re.search(r"class\s+(MythosShort_\w+)\s*\(", code)
        if match:
            return match.group(1)
        # Fallback
        match = re.search(r"class\s+(\w+)\s*\(\s*ThreeDScene\s*\)", code)
        if match:
            return match.group(1)
        return f"MythosShort_{problem_id}"
