"""
Narration Generator V2 - Gemini or Claude generates plain-text narration script.
No section markers, no voiceover sync - just natural speech that edge-tts will speak.
"""
import sys
from pathlib import Path
from typing import Dict

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import settings

# Try google.genai first (new), fall back to google.generativeai (deprecated)
try:
    from google import genai as google_genai
    from google.genai import types as genai_types
    GENAI_NEW = True
except ImportError:
    GENAI_NEW = False

try:
    import google.generativeai as genai_old
    GENAI_OLD = True
except ImportError:
    GENAI_OLD = False

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

try:
    import boto3
    import json as _json
    BOTO3_AVAILABLE = True
except ImportError:
    BOTO3_AVAILABLE = False


NARRATION_PROMPT = """You are writing a 45-60 second spoken narration for a YouTube Shorts math/science video.
The narration will be spoken aloud by a text-to-speech voice while animations play on screen.

PROBLEM:
Title: {title}
Hook: {hook}
Statement: {problem_statement}
Solution: {solution}
Answer: {answer}
Why interesting: {why_interesting}

RULES:
- Write ONLY the spoken words — no stage directions, no [brackets], no section labels
- Conversational, enthusiastic tone — like you're explaining to a curious friend
- Build suspense before revealing the answer
- 120-150 words total (fits 45-60 seconds at normal TTS pace)
- End with a "like and subscribe" style closer
- No math notation in the script — spell it out (say "pi r squared" not "πr²")

Output only the narration text, nothing else."""


class NarrationGeneratorV2:
    """Generate plain-text narration using Gemini or Claude."""

    def __init__(self, backend: str = "gemini"):
        """
        Args:
            backend: "gemini" or "claude"
        """
        self.backend = backend

    def generate(self, problem: Dict) -> str:
        """
        Generate narration text for a problem.

        Returns:
            Plain narration string, ~120-150 words.
        """
        solution = problem.get("solution_outline") or problem.get("solution_steps", [])
        if isinstance(solution, list):
            solution = ". ".join(solution)

        prompt = NARRATION_PROMPT.format(
            title=problem.get("title", ""),
            hook=problem.get("hook", ""),
            problem_statement=problem.get("problem_statement", ""),
            solution=solution,
            answer=problem.get("answer", ""),
            why_interesting=problem.get("why_interesting", ""),
        )

        if self.backend == "gemini":
            return self._generate_gemini(prompt)
        elif self.backend == "claude":
            return self._generate_claude(prompt)
        elif self.backend == "claude_bedrock":
            return self._generate_claude_bedrock(prompt)
        else:
            raise ValueError(f"Unknown backend: {self.backend}")

    # ------------------------------------------------------------------
    def _generate_gemini(self, prompt: str) -> str:
        if GENAI_NEW:
            client = google_genai.Client(api_key=settings.GOOGLE_API_KEY)
            response = client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=prompt,
            )
            return response.text.strip()
        elif GENAI_OLD:
            genai_old.configure(api_key=settings.GOOGLE_API_KEY)
            model = genai_old.GenerativeModel("gemini-3-flash-preview")
            response = model.generate_content(prompt)
            return response.text.strip()
        else:
            raise ImportError("Install google-genai: pip install google-genai")

    def _generate_claude(self, prompt: str) -> str:
        if not ANTHROPIC_AVAILABLE:
            raise ImportError("Install anthropic: pip install anthropic")
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        message = client.messages.create(
            model="claude-3-5-haiku-20241022",  # cheap + fast for narration
            max_tokens=512,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text.strip()

    def _generate_claude_bedrock(self, prompt: str) -> str:
        if not BOTO3_AVAILABLE:
            raise ImportError("Install boto3: pip install boto3")
        model_id = getattr(settings, "BEDROCK_MODEL_ID",
                           "us.anthropic.claude-sonnet-4-5-20250929-v1:0")
        client = boto3.client("bedrock-runtime", region_name=settings.AWS_REGION)
        response = client.invoke_model(
            modelId=model_id,
            body=_json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 512,
                "messages": [{"role": "user", "content": prompt}],
            }),
            contentType="application/json",
            accept="application/json",
        )
        body = _json.loads(response["body"].read())
        return body["content"][0]["text"].strip()


# Quick test
if __name__ == "__main__":
    sample = {
        "title": "The Napkin Ring Paradox",
        "hook": "Two rings, different sizes — but the exact same volume. How?",
        "problem_statement": "Drill a hole through two spheres of different sizes so the resulting rings have the same height. Which ring has more material?",
        "solution_outline": [
            "Let h be the ring height, r the hole radius, R the sphere radius.",
            "Volume of ring = pi * h^3 / 6 — R and r cancel out completely.",
        ],
        "answer": "They have equal volume! The size of the original sphere doesn't matter.",
        "why_interesting": "The answer depends only on the height, not the sphere size.",
    }
    gen = NarrationGeneratorV2(backend="gemini")
    text = gen.generate(sample)
    print(text)
    print(f"\nWord count: {len(text.split())}")
