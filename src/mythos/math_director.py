"""
Math Director — Stage 1 of the Mythos chain.

Takes a problem dict and returns a math dossier:
- Exact LaTeX split into addressable parts
- Term glossary (plain-language per part)
- Color identity map (symbol → CORAL/SKY/OLIVE/GOLD)
- Derivation + common misreading

Output: dict (math_dossier)
"""
import json
import sys
from pathlib import Path
from typing import Dict

import boto3

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import settings

MATH_DIRECTOR_PROMPT = """You are a Math Director for a 60-second vertical YouTube Short.

Your job: take this problem and produce a precise math dossier so the
code generator can address EVERY formula term individually by index.

PROBLEM:
- Title: {title}
- Category: {category}
- Hook: {hook}
- Problem statement: {problem_statement}
- Solution steps: {solution}
- Answer: {answer}

RULES:
1. Split every formula into an ORDERED LIST of LaTeX fragments.
   Each fragment becomes one argument in MathTex(...), so the camera
   can address it by part index. NEVER use one monolithic LaTeX string.
   Example for E = mc²:
   latex_parts: ["E", "=", "m", "c", "^2"]

2. For each formula, produce a term_glossary:
   - part_index (0-based)
   - plain_words: one short sentence (≤12 words), caption-ready
   - identity: one of [matter, light, mass, interaction, structure]
   - zoom_worthy: true if this term deserves a camera zoom

3. color_identity map — pick ONE color per recurring symbol:
   - matter    → coral   #d97757
   - light     → sky     #6a9bcc
   - mass/structure → olive #788c5d
   - interaction → gold  #d4a27f
   A symbol keeps the SAME color for the entire video.

4. Keep formulas to 2-3 max for a 60s Short. Focus on the KEY equation.

5. numbers: any constant shown on screen with its precise value and
   why each decimal matters (or "exact" if symbolic).

6. derivation_or_motivation: 2-3 sentences where the formula comes from.

7. common_misreading: what a newcomer wrongly assumes — captions preempt this.

OUTPUT: valid JSON only, no markdown fences, exactly this structure:
{{
  "formulas": [
    {{
      "id": "f0",
      "latex_parts": ["...", "...", "..."],
      "term_glossary": [
        {{
          "part_index": 0,
          "plain_words": "...",
          "identity": "matter",
          "zoom_worthy": true
        }}
      ],
      "derivation_or_motivation": "...",
      "common_misreading": "..."
    }}
  ],
  "color_identity": {{
    "symbol": "identity"
  }},
  "numbers": [
    {{
      "symbol": "...",
      "value": "...",
      "why": "..."
    }}
  ],
  "key_visual_concept": "one sentence describing the single most important thing to show visually"
}}
"""


class MathDirector:
    def __init__(self):
        self.model_id = getattr(
            settings, "BEDROCK_MODEL_ID",
            "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
        )
        self.client = boto3.client("bedrock-runtime", region_name=settings.AWS_REGION)

    def run(self, problem: Dict) -> Dict:
        solution = problem.get("solution_outline") or problem.get("solution_steps", [])
        if isinstance(solution, list):
            solution = "\n".join(f"- {s}" for s in solution)

        prompt = MATH_DIRECTOR_PROMPT.format(
            title=problem.get("title", ""),
            category=problem.get("category", "math"),
            hook=problem.get("hook", ""),
            problem_statement=problem.get("problem_statement", ""),
            solution=solution,
            answer=problem.get("answer", ""),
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

        # Strip markdown fences if present
        import re
        raw = re.sub(r"^```json\s*\n", "", raw)
        raw = re.sub(r"^```\s*\n", "", raw)
        raw = re.sub(r"\n```\s*$", "", raw)
        raw = raw.strip()

        try:
            return json.loads(raw)
        except json.JSONDecodeError as e:
            # Return minimal fallback so pipeline continues
            return {
                "formulas": [],
                "color_identity": {},
                "numbers": [],
                "key_visual_concept": problem.get("hook", ""),
                "_parse_error": str(e),
                "_raw": raw[:500],
            }
