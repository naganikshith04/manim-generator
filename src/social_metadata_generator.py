"""
Social media metadata generator for Instagram and TikTok.
Uses Claude Bedrock (same as YouTube metadata generator) with platform-specific prompts.
"""
import json
import sys
from pathlib import Path
from typing import Dict

import boto3

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import settings


class SocialMetadataGenerator:
    """Generate platform-optimized captions/hashtags for Instagram and TikTok."""

    def __init__(self):
        self.bedrock = boto3.client(
            service_name="bedrock-runtime",
            region_name="us-east-1",
        )
        self.model_id = settings.BEDROCK_MODEL_ID

    # ── Instagram ─────────────────────────────────────────────────────────
    def generate_instagram_caption(self, problem: Dict) -> str:
        """
        Generate an Instagram Reels caption (≤ 2200 chars).
        Returned string = caption text + hashtag block.
        """
        category = problem.get("category", "math")
        hook     = problem.get("hook", problem.get("title", "Math challenge"))

        # Read series day number if available (per-channel state)
        series_day = ""
        try:
            import json as _json
            from pathlib import Path as _Path
            _cat = category.lower() if category else ''
            _ai_cats = {'ai','machine_learning','neural_networks','deep_learning','transformers','llms','nlp','computer_vision','reinforcement_learning'}
            _cs_cats = {'dsa','data_structures','algorithms','systems','os','networking','databases','computer_science'}
            if _cat in _ai_cats:
                _state_file = 'series_state_ai.json'
            elif _cat in _cs_cats:
                _state_file = 'series_state_cs.json'
            else:
                _state_file = 'series_state.json'
            _sf = _Path(__file__).parent.parent / 'data' / _state_file
            if _sf.exists():
                _state = _json.loads(_sf.read_text())
                _day = _state.get('day', 0)
                if _day > 0:
                    series_day = f"[Day {_day}/30]"
        except Exception:
            pass

        prompt = f"""Generate an Instagram Reels caption for an educational math short video.

Video content:
- Hook: {hook}
- Topic: {problem.get('title', '')}
- Category: {category}
- Problem: {problem.get('problem_statement', '')[:200]}
- Series marker to prepend: "{series_day}"

Requirements:
1. Start the caption with: {series_day} (if provided, put it on its own line at the very top)
2. 2-3 sentence caption. Conversational, curiosity-driven. Ends with a question or call-to-action like "Drop your answer below! 👇"
3. Emojis are fine (1-2 per sentence max).
4. Blank line, then 20-25 hashtags starting with #MathShorts.
   Mix: niche (#MathShorts #MathDaily #MathTok), broad (#Education #STEM #Learning), engagement (#FYP #Viral #Trending).

Output ONLY the caption + hashtag block, nothing else:"""

        try:
            resp = self.bedrock.invoke_model(
                modelId=self.model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 600,
                    "temperature": 0.7,
                    "messages": [{"role": "user", "content": prompt}],
                }),
            )
            text = json.loads(resp["body"].read())["content"][0]["text"]
            text = text.strip()
            # Ensure day tag is present if we have one
            if series_day and not text.startswith(series_day):
                text = f"{series_day}\n{text}"
            return text[:2200]
        except Exception as e:
            print(f"[IGMeta] Fallback due to: {e}")
            return self._fallback_instagram(problem)

    # ── TikTok ────────────────────────────────────────────────────────────
    def generate_tiktok_caption(self, problem: Dict) -> str:
        """
        Generate a TikTok caption (≤ 2200 chars).
        TikTok style: punchy, casual, trending hashtags inline.
        """
        category = problem.get("category", "math")
        hook     = problem.get("hook", problem.get("title", "Math challenge"))

        prompt = f"""Generate a TikTok caption for a short math education video.

Video content:
- Hook: {hook}
- Category: {category}
- Problem: {problem.get('problem_statement', '')[:200]}

Requirements:
1. 1-2 punchy sentences max. TikTok energy — casual, viral, use direct address ("you").
   Example style: "POV: you ACTUALLY understood probability today 😭" or "Most people get this wrong first try 👀"
2. End with: "Comment your answer! ⬇️"
3. Then on same line (space-separated) 12-15 hashtags:
   MUST include: #fyp #foryou #learnontiktok #mathtok
   Add: #math #maths #mathshorts #education #stem + 3-4 category-specific

Output ONLY caption + hashtags on one or two lines, nothing else:"""

        try:
            resp = self.bedrock.invoke_model(
                modelId=self.model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 400,
                    "temperature": 0.8,
                    "messages": [{"role": "user", "content": prompt}],
                }),
            )
            text = json.loads(resp["body"].read())["content"][0]["text"]
            return text.strip()[:2200]
        except Exception as e:
            print(f"[TTMeta] Fallback due to: {e}")
            return self._fallback_tiktok(problem)

    # ── Fallbacks ─────────────────────────────────────────────────────────
    def _fallback_instagram(self, problem: Dict) -> str:
        cat  = problem.get("category", "math").title()
        hook = problem.get("hook", "Can you solve this? 🧠")
        return (
            f"{hook}\n\n"
            f"Drop your answer in the comments! 👇 Subscribe for daily math shorts.\n\n"
            f"#MathShorts #Math #MathDaily #{cat} #Education #STEM #MathPuzzle "
            f"#BrainTeaser #MathChallenge #LearnMath #MathLover #Mathematics "
            f"#MathTok #School #Learning #Knowledge #Reels #FYP #Viral #Trending "
            f"#MathFacts #ThinkSmart #ProblemSolving"
        )

    def _fallback_tiktok(self, problem: Dict) -> str:
        cat  = problem.get("category", "math").lower()
        hook = problem.get("hook", "Can you solve this?")
        return (
            f"{hook} Comment your answer! ⬇️ "
            f"#fyp #foryou #learnontiktok #mathtok #math #maths #mathshorts "
            f"#education #stem #{cat} #brainteaser #mathchallenge #viral #trending"
        )


# ── CLI test ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    gen = SocialMetadataGenerator()

    test_problem = {
        "id": "prob_test",
        "title": "What is the probability of rolling a 6 twice in a row?",
        "hook": "Most people get this wrong on the first try",
        "category": "probability",
        "problem_statement": "Two fair dice are rolled. What is the probability that both show a 6?",
        "answer": "1/36",
    }

    print("=" * 60)
    print("INSTAGRAM CAPTION:")
    print("=" * 60)
    ig = gen.generate_instagram_caption(test_problem)
    print(ig)

    print("\n" + "=" * 60)
    print("TIKTOK CAPTION:")
    print("=" * 60)
    tt = gen.generate_tiktok_caption(test_problem)
    print(tt)
