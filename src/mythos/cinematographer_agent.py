"""
Cinematographer Agent — Stage 2 of the Mythos chain.

Takes problem + math dossier, returns a beat-by-beat shot list.
The code generator executes this literally.

Shot verbs (the only legal camera/action words):
  HEADLINE  — full-screen plain statement
  SHOW      — bring a mobject on stage
  ZOOM_IN   — fly into a target
  PULL_BACK — restore context
  TERM_TOUR — walk formula term by term
  TILT_3D   — enter 3D set piece (phi 50-65 deg)
  ORBIT     — ambient rotation
  RETURN_2D — back to flat stage
  CAPTION   — lower-third line
  TRANSFORM — morph one mobject to another
  BEAT      — deliberate stillness

Output: dict (shot_list)
"""
import json
import re
import sys
from pathlib import Path
from typing import Dict

import boto3

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import settings

CINEMATOGRAPHER_PROMPT = """You are a Cinematographer writing a shot list for a 60-second vertical YouTube Short.

This is a 9:16 portrait Manim animation. The camera is your narrator.

PROBLEM:
- Title: {title}
- Category: {category}
- Hook: {hook}
- Key visual concept: {key_visual_concept}
- Total duration: ~{duration:.0f} seconds

MATH DOSSIER (what formulas exist and their parts):
{math_dossier}

YOUR GRAMMAR — only these verbs:
  HEADLINE  — full-screen plain text (font ≥ 60), then fade. Use for every new idea.
  SHOW      — bring a mobject/formula on stage (specify object_id, position)
  ZOOM_IN   — fly into a target (specify object_id + part_index for MathTex, zoom 1.5-2.0)
  PULL_BACK — restore context after zoom (zoom back to 1.0)
  TERM_TOUR — sequence of zoom stops across formula parts with one caption each
  TILT_3D   — leave flat stage for 3D set piece (phi 50-65 deg, theta -45 deg)
  ORBIT     — ambient rotation during 3D (rate ≤ 0.05, duration 3-4s)
  RETURN_2D — back to top-down stage
  CAPTION   — lower-third italic line (≤ 12 words, plain language)
  TRANSFORM — morph one mobject into another
  BEAT      — stillness (0.5-1.5s)

HOUSE RULES:
1. A HEADLINE precedes every new idea — no exceptions
2. Every ZOOM_IN must be followed by PULL_BACK — never leave the viewer lost inside a formula
3. Every formula on screen must have a live CAPTION
4. At most 2 text elements visible simultaneously
5. The "big reveal" gets your slowest zoom: 2.0x, hold 2s, let it breathe
6. Portrait format: keep all content in the top 65% of frame (below -2.5 Manim units = subtitle zone)
7. Use TILT_3D + ORBIT for at least one set piece if the topic has geometry/3D
8. Total shots should sum to ~{duration:.0f} seconds

TARGET STRUCTURE for a {duration:.0f}s Short:
  0-6s:   HEADLINE hook → eye-catching SHOW of main visual
  6-20s:  Setup — SHOW problem visually with CAPTIONS
  20-40s: Solution — TERM_TOUR or ZOOM_IN on formula, TRANSFORM steps
  40-{duration:.0f}s: Big reveal — slowest ZOOM_IN, final CAPTION answer

OUTPUT: valid JSON only, no markdown fences:
{{
  "shots": [
    {{
      "beat": 1,
      "verb": "HEADLINE",
      "target": null,
      "params": {{"text": "...", "hold": 1.5}},
      "caption_text": null,
      "seconds": 2.5
    }},
    {{
      "beat": 2,
      "verb": "SHOW",
      "target": "f0",
      "params": {{"position": "UP*2", "font_size": 44}},
      "caption_text": "The key equation",
      "seconds": 2.0
    }}
  ],
  "camera_score": "One paragraph describing the overall camera rhythm."
}}
"""


class CinematographerAgent:
    def __init__(self):
        self.model_id = getattr(
            settings, "BEDROCK_MODEL_ID",
            "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
        )
        self.client = boto3.client("bedrock-runtime", region_name=settings.AWS_REGION)

    def run(self, problem: Dict, math_dossier: Dict, duration: float) -> Dict:
        # Summarize math dossier for the prompt
        dossier_summary = json.dumps({
            "formulas": [
                {
                    "id": f.get("id"),
                    "latex_parts": f.get("latex_parts", []),
                    "zoom_worthy_parts": [
                        t for t in f.get("term_glossary", [])
                        if t.get("zoom_worthy")
                    ],
                }
                for f in math_dossier.get("formulas", [])
            ],
            "key_visual_concept": math_dossier.get("key_visual_concept", ""),
            "color_identity": math_dossier.get("color_identity", {}),
        }, indent=2)

        prompt = CINEMATOGRAPHER_PROMPT.format(
            title=problem.get("title", ""),
            category=problem.get("category", "math"),
            hook=problem.get("hook", ""),
            key_visual_concept=math_dossier.get("key_visual_concept", problem.get("hook", "")),
            duration=duration,
            math_dossier=dossier_summary,
        )

        response = self.client.invoke_model(
            modelId=self.model_id,
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 2048,
                "messages": [{"role": "user", "content": prompt}],
            }),
            contentType="application/json",
            accept="application/json",
        )

        body = json.loads(response["body"].read())
        raw = body["content"][0]["text"].strip()

        raw = re.sub(r"^```json\s*\n", "", raw)
        raw = re.sub(r"^```\s*\n", "", raw)
        raw = re.sub(r"\n```\s*$", "", raw)
        raw = raw.strip()

        try:
            return json.loads(raw)
        except json.JSONDecodeError as e:
            return {
                "shots": [],
                "camera_score": "fallback — JSON parse failed",
                "_parse_error": str(e),
                "_raw": raw[:500],
            }
