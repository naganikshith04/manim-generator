"""
Problem Curator - Evaluate and generate problems for YouTube Shorts

Usage:
    python problem_curator.py --score data/problems.json
    python problem_curator.py --generate 10
    python problem_curator.py --evaluate "Your problem here"
"""

import json
import logging
from pathlib import Path
from typing import Dict, List
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

try:
    from config import settings
    from src.ai_agents import ManimCodeGenerator
    import google.generativeai as genai
except ImportError as e:
    print(f"Warning: Some imports failed: {e}")

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)


class ProblemScorer:
    """Score problems based on YouTube Shorts suitability"""
    
    def __init__(self):
        self.criteria = {
            'visual_potential': 25,
            'wow_factor': 25,
            'accessibility': 20,
            'brevity': 15,
            'shareability': 15
        }
        self.min_score = 70
    
    def score_problem(self, problem: Dict) -> Dict:
        """
        Score a problem on multiple criteria
        
        Returns dict with scores and feedback
        """
        scores = {}
        feedback = []
        
        # 1. Visual Potential (25 points)
        visual_score = self._score_visual_potential(problem)
        scores['visual_potential'] = visual_score
        if visual_score < 15:
            feedback.append(f"⚠ Low visual potential ({visual_score}/25). Add more geometric/visual elements.")
        
        # 2. Wow Factor (25 points)
        wow_score = self._score_wow_factor(problem)
        scores['wow_factor'] = wow_score
        if wow_score < 15:
            feedback.append(f"⚠ Needs more surprise factor ({wow_score}/25). Look for counterintuitive results.")
        
        # 3. Accessibility (20 points)
        access_score = self._score_accessibility(problem)
        scores['accessibility'] = access_score
        if access_score < 12:
            feedback.append(f"⚠ Too complex ({access_score}/20). Simplify for broader audience.")
        
        # 4. Brevity (15 points)
        brevity_score = self._score_brevity(problem)
        scores['brevity'] = brevity_score
        if brevity_score < 10:
            feedback.append(f"⚠ Too long ({brevity_score}/15). Solution should fit in 60 seconds.")
        
        # 5. Shareability (15 points)
        share_score = self._score_shareability(problem)
        scores['shareability'] = share_score
        if share_score < 10:
            feedback.append(f"⚠ Limited viral potential ({share_score}/15). Need stronger hook.")
        
        # Calculate total
        total_score = sum(scores.values())
        grade = self._get_grade(total_score)
        approved = total_score >= self.min_score
        
        return {
            'scores': scores,
            'total_score': total_score,
            'grade': grade,
            'approved': approved,
            'feedback': feedback,
            'recommendation': self._get_recommendation(total_score, scores)
        }
    
    def _score_visual_potential(self, problem: Dict) -> int:
        """Score visual potential (0-25)"""
        category = problem.get('category', '').lower()
        statement = problem.get('problem_statement', '').lower()
        
        # High visual categories
        if category in ['geometry', 'visual_proof', 'transformations']:
            return 25
        
        # Medium visual
        if category in ['combinatorics', 'number_theory', 'patterns']:
            return 20
        
        # Check statement for visual keywords
        visual_keywords = ['shape', 'circle', 'square', 'triangle', 'draw', 
                          'diagram', 'pattern', 'arrange', 'fold', 'rotate']
        if any(kw in statement for kw in visual_keywords):
            return 20
        
        # Check for probability (can visualize)
        if category == 'probability':
            return 18
        
        # Default for algebra
        return 10
    
    def _score_wow_factor(self, problem: Dict) -> int:
        """Score surprise/wow factor (0-25)"""
        title = problem.get('title', '').lower()
        statement = problem.get('problem_statement', '').lower()
        category = problem.get('category', '').lower()
        
        # Keywords that indicate surprises
        wow_keywords = ['paradox', 'surprising', 'counterintuitive', 'trick',
                       'magic', 'puzzle', 'riddle', 'seems impossible']
        
        if any(kw in title or kw in statement for kw in wow_keywords):
            return 25
        
        # Famous problems
        famous = ['monty hall', 'birthday paradox', 'fibonacci', 'golden ratio',
                 'two doors', 'prisoner']
        if any(f in title.lower() or f in statement for f in famous):
            return 25
        
        # Probability paradoxes
        if category == 'probability' and 'paradox' in title:
            return 25
        
        # Logic puzzles
        if category == 'logic_puzzles':
            return 20
        
        # Pattern discoveries
        if 'pattern' in statement or 'sequence' in statement:
            return 15
        
        return 10
    
    def _score_accessibility(self, problem: Dict) -> int:
        """Score accessibility (0-20)"""
        difficulty = problem.get('difficulty', 'medium').lower()
        statement = problem.get('problem_statement', '').lower()
        
        # Check for difficulty
        if difficulty == 'easy':
            base_score = 20
        elif difficulty == 'medium':
            base_score = 15
        else:
            base_score = 10
        
        # Penalize advanced concepts
        advanced_keywords = ['derivative', 'integral', 'matrix', 'vector',
                            'calculus', 'complex', 'modular', 'topology']
        if any(kw in statement for kw in advanced_keywords):
            base_score -= 10
        
        # Reward simple concepts
        simple_keywords = ['add', 'count', 'basic', 'simple', 'elementary']
        if any(kw in statement for kw in simple_keywords):
            base_score = min(20, base_score + 3)
        
        return max(0, min(20, base_score))
    
    def _score_brevity(self, problem: Dict) -> int:
        """Score brevity (0-15)"""
        statement = problem.get('problem_statement', '')
        solution = problem.get('solution_outline', [])
        
        # Estimate based on statement length
        statement_words = len(statement.split())
        
        if statement_words < 30:
            base_score = 15
        elif statement_words < 50:
            base_score = 10
        elif statement_words < 80:
            base_score = 5
        else:
            base_score = 0
        
        # Check solution steps
        if isinstance(solution, list):
            if len(solution) <= 3:
                base_score = min(15, base_score + 3)
            elif len(solution) > 5:
                base_score = max(0, base_score - 3)
        
        return base_score
    
    def _score_shareability(self, problem: Dict) -> int:
        """Score shareability/viral potential (0-15)"""
        title = problem.get('title', '').lower()
        category = problem.get('category', '').lower()
        
        # Viral categories
        if category in ['probability', 'logic_puzzles', 'visual_proof']:
            base_score = 15
        elif category in ['geometry', 'number_theory']:
            base_score = 12
        else:
            base_score = 8
        
        # Viral title patterns
        viral_patterns = ['99%', 'will surprise', 'can you', 'most people',
                         'broke the internet', 'stumps', 'viral']
        if any(p in title for p in viral_patterns):
            base_score = min(15, base_score + 3)
        
        return base_score
    
    def _get_grade(self, score: int) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
    
    def _get_recommendation(self, total: int, scores: Dict) -> str:
        """Get recommendation based on scores"""
        if total >= 90:
            return "🌟 EXCELLENT! Perfect for viral shorts. Prioritize for production."
        elif total >= 80:
            return "✓ VERY GOOD! Great candidate for video. Queue for production."
        elif total >= 70:
            return "✓ GOOD. Approved but could enhance visual/wow factor."
        elif total >= 60:
            return "⚠ NEEDS WORK. Close to threshold. Enhance weak areas."
        else:
            return "✗ NOT SUITABLE. Significant improvements needed or skip."


class ProblemGenerator:
    """Generate new problems / concept scripts via Claude Bedrock."""

    def __init__(self):
        try:
            import boto3
            self._bedrock = boto3.client(
                service_name="bedrock-runtime",
                region_name=getattr(settings, "AWS_REGION", "us-east-1"),
            )
            self._model = getattr(
                settings, "BEDROCK_MODEL_ID",
                "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
            )
            self.available = True
        except Exception as e:
            logger.warning(f"Bedrock not available: {e}")
            self.available = False
    
    def generate_problems(self, count: int = 10, category: str = None,
                           trending_hooks: List[str] = None,
                           concept: str = None,
                           channel: str = "math") -> List[Dict]:
        """Generate new problems / concept scripts using AI.

        Args:
            count:          Number of candidates to generate.
            category:       Category filter (math) or concept label (cs/ai).
            trending_hooks: Real viral YouTube title strings to inspire content.
            concept:        Specific concept to explain (cs/ai channels only).
            channel:        "math" | "cs" | "ai" — changes prompt style entirely.
        """
        if not self.available:
            logger.error("AI generation not available. Check GOOGLE_API_KEY.")
            return []

        # ── Trending hooks section ────────────────────────────────────────────
        hooks_section = ""
        if trending_hooks:
            # Split into concept-specific vs style examples if available
            # trending_hooks = concept_titles + style_titles (passed from pipeline)
            mid = min(5, len(trending_hooks) // 2) if len(trending_hooks) > 6 else len(trending_hooks)
            concept_ex = trending_hooks[:mid]
            style_ex   = trending_hooks[mid:]

            concept_block = "\n".join(f"  • {h}" for h in concept_ex) if concept_ex else ""
            style_block   = "\n".join(f"  • {h}" for h in style_ex[:5]) if style_ex else ""

            hooks_section = f"""
TREND DATA — real YouTube Shorts performing well right now:

Concept-specific titles (what people search & click for this topic):
{concept_block if concept_block else "  (none found)"}

Hook style from top-performing channels (copy the FORMAT, not the content):
{style_block if style_block else "  (none found)"}

Rules:
- Do NOT copy these titles verbatim
- Borrow the QUESTION FORMAT and SURPRISE ANGLE
- Apply them to the specific concept/problem you're generating

Our channel data shows:
- Question titles ("Why does X?", "Can you solve X?") get 19% more views
- 48–61 second sweet spot
- Counterintuitive surprises drive the most shares
"""

        # ── Channel-specific prompts ──────────────────────────────────────────
        if channel in ("cs", "ai") and concept:
            prompt = self._concept_explanation_prompt(
                count, concept, category, hooks_section, channel
            )
        else:
            prompt = self._math_problem_prompt(
                count, category, hooks_section
            )

        return self._call_gemini(prompt)

    def _math_problem_prompt(self, count: int, category: str, hooks_section: str) -> str:
        category_filter = f" in the '{category}' category" if category else ""
        return f"""Generate {count} math problems perfect for 60-second YouTube Shorts{category_filter}.
{hooks_section}
PROVEN PATTERNS from our channel (use these):
- Question-format titles: "Why does X happen?" / "Can you solve X?"
- Counterintuitive results that make viewers say "wait, what?!"
- Visual proof style: show don't tell
- 48–61 second sweet spot

For each problem, provide:
- id: (format: category_###)
- title: (question-format, catchy, NO "Day X/30" prefix)
- category: (geometry/probability/number_theory/combinatorics/logic_puzzles/algebra)
- difficulty: (easy/medium)
- problem_statement: (clear, concise, poses the surprise)
- solution_outline: (3-5 key visual steps as list)
- why_interesting: (the counterintuitive "wow" factor)
- visual_elements: (what to animate - list 3-4 items)
- hook: (first spoken sentence — must create curiosity immediately)
- estimated_duration: (seconds, 48-61)

Return as valid JSON array."""

    def _concept_explanation_prompt(self, count: int, concept: str,
                                     category: str, hooks_section: str,
                                     channel: str) -> str:
        channel_context = {
            "cs": "software engineers and CS students. Think Fireship's 100-Seconds style: explain ONE concept with a surprising real-world angle.",
            "ai": "AI/ML practitioners and curious learners. Think 3Blue1Brown: visual intuition first, formulas never.",
        }.get(channel, "curious learners")

        return f"""Generate {count} YouTube Shorts scripts explaining the concept: "{concept}"
Target audience: {channel_context}
{hooks_section}
PROVEN HOOK PATTERNS:
- "Why [technology] does [surprising thing]" — best retention
- "The [X] that [unexpected outcome]" 
- "How [big company] uses [concept] to do [impressive thing]"
- Direct question: "Can you explain [concept] in 60 seconds?"

For each script, provide exactly this JSON structure:
- id: (format: {category or channel}_###)
- title: (question or "Why..." format, under 60 chars, no hashtags)
- category: ("{category or channel}")
- difficulty: ("easy" or "medium")
- problem_statement: (the concept being explained — 1-2 sentences, the surprising angle)
- solution_outline: (3-5 KEY VISUAL STEPS to explain this concept — what Manim should show)
- why_interesting: (why this matters / the real-world application or surprising fact)
- visual_elements: (3-4 specific Manim animations to use)
- hook: (first spoken sentence — must hook in 3 seconds)
- estimated_duration: (seconds, 48-61)

Each script must explain ONLY "{concept}" — no other concepts.
Vary the angle across the {count} variants (different real-world examples, different visual approaches).

Return as valid JSON array."""

    def _call_gemini(self, prompt: str) -> List[Dict]:
        """Call Claude Bedrock and parse the JSON response."""
        import re, json as _json
        try:
            body = _json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 4000,
                "temperature": 0.8,
                "messages": [{"role": "user", "content": prompt}],
            })
            resp = self._bedrock.invoke_model(modelId=self._model, body=body)
            text = _json.loads(resp["body"].read())["content"][0]["text"].strip()

            if '```json' in text:
                text = text.split('```json')[1].split('```')[0].strip()
            elif '```' in text:
                text = text.split('```')[1].split('```')[0].strip()

            text = re.sub(r',(\s*[}\]])', r'\1', text)

            try:
                problems = json.loads(text)
            except json.JSONDecodeError:
                text = re.sub(r'//.*?\n', '\n', text)
                text = re.sub(r'/\*.*?\*/', '', text, flags=re.DOTALL)
                try:
                    problems = json.loads(text)
                except Exception:
                    logger.error("Could not parse Gemini response as JSON")
                    return []

            if not isinstance(problems, list):
                logger.error("Gemini response is not a JSON array")
                return []

            logger.info(f"✓ Generated {len(problems)} items")
            return problems

        except Exception as e:
            logger.error(f"Gemini call failed: {e}")
            return []


def score_problems_file(filepath: Path):
    """Score all problems in a JSON file"""
    logger.info(f"\n📊 SCORING PROBLEMS: {filepath.name}")
    logger.info("="*80)
    
    with open(filepath, 'r', encoding='utf-8') as f:
        problems = json.load(f)
    
    scorer = ProblemScorer()
    results = []
    
    for problem in problems:
        result = scorer.score_problem(problem)
        problem_id = problem.get('id', 'unknown')
        title = problem.get('title', 'Untitled')
        
        # Display results
        status = "✓ APPROVED" if result['approved'] else "✗ REJECTED"
        logger.info(f"\n{problem_id}: {title}")
        logger.info(f"Score: {result['total_score']}/100 (Grade: {result['grade']}) {status}")
        logger.info(f"  Visual: {result['scores']['visual_potential']}/25")
        logger.info(f"  Wow: {result['scores']['wow_factor']}/25")
        logger.info(f"  Access: {result['scores']['accessibility']}/20")
        logger.info(f"  Brevity: {result['scores']['brevity']}/15")
        logger.info(f"  Share: {result['scores']['shareability']}/15")
        
        if result['feedback']:
            logger.info("  Feedback:")
            for fb in result['feedback']:
                logger.info(f"    {fb}")
        
        logger.info(f"  → {result['recommendation']}")
        
        results.append({
            'problem_id': problem_id,
            'title': title,
            **result
        })
    
    # Summary
    approved = [r for r in results if r['approved']]
    avg_score = sum(r['total_score'] for r in results) / len(results)
    
    logger.info(f"\n{'='*80}")
    logger.info("SUMMARY")
    logger.info("="*80)
    logger.info(f"Total problems: {len(results)}")
    logger.info(f"Approved (≥70): {len(approved)} ({len(approved)/len(results)*100:.1f}%)")
    logger.info(f"Average score: {avg_score:.1f}/100")
    logger.info(f"\nGrade distribution:")
    for grade in ['A', 'B', 'C', 'D', 'F']:
        count = len([r for r in results if r['grade'] == grade])
        if count > 0:
            logger.info(f"  {grade}: {count} problem(s)")
    
    return results


def generate_new_problems(count: int, category: str = None):
    """Generate new problems with AI"""
    logger.info(f"\n🤖 GENERATING {count} NEW PROBLEMS")
    if category:
        logger.info(f"Category: {category}")
    logger.info("="*80)
    
    generator = ProblemGenerator()
    problems = generator.generate_problems(count, category)
    
    if not problems:
        logger.error("No problems generated")
        return
    
    # Load existing problems to check for duplicate IDs
    output_file = Path('data/generated_problems.json')
    existing_ids = set()
    existing = []
    
    if output_file.exists():
        try:
            with open(output_file, 'r', encoding='utf-8') as f:
                existing = json.load(f)
                existing_ids = {p.get('id', '') for p in existing}
        except:
            pass
    
    # Also check main problems file
    main_problems_file = Path('data/problems.json')
    if main_problems_file.exists():
        try:
            with open(main_problems_file, 'r', encoding='utf-8') as f:
                main_problems = json.load(f)
                existing_ids.update({p.get('id', '') for p in main_problems})
        except:
            pass
    
    # Score and ensure unique IDs
    scorer = ProblemScorer()
    approved = []
    
    from datetime import datetime
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    
    for i, problem in enumerate(problems, 1):
        result = scorer.score_problem(problem)
        problem['quality_score'] = result['total_score']
        problem['quality_grade'] = result['grade']
        
        # Ensure unique ID
        original_id = problem.get('id', f'generated_{i}')
        problem_id = original_id
        
        # If ID exists, make it unique with timestamp
        if problem_id in existing_ids:
            category_prefix = problem.get('category', 'problem')[:3]
            problem_id = f"{category_prefix}_{timestamp}_{i:03d}"
            problem['id'] = problem_id
            logger.info(f"\n{i}. {problem.get('title', 'Untitled')}")
            logger.info(f"   ID changed: {original_id} → {problem_id} (duplicate)")
        else:
            logger.info(f"\n{i}. {problem.get('title', 'Untitled')}")
            logger.info(f"   ID: {problem_id}")
        
        existing_ids.add(problem_id)  # Mark as used
        
        logger.info(f"   Score: {result['total_score']}/100 ({result['grade']})")
        logger.info(f"   {result['recommendation']}")
        
        if result['approved']:
            approved.append(problem)
    
    # Save approved problems
    if approved:
        output_file.parent.mkdir(exist_ok=True)
        
        # Append new ones
        existing.extend(approved)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(existing, f, indent=2, ensure_ascii=False)
        
        logger.info(f"\n✓ Saved {len(approved)} approved problems to {output_file}")
        logger.info(f"  Total in library: {len(existing)} problems")
    
    logger.info(f"\n{'='*80}")
    logger.info(f"Generated: {len(problems)}")
    logger.info(f"Approved: {len(approved)} ({len(approved)/len(problems)*100:.1f}%)")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Problem Curator - Score and generate problems")
    parser.add_argument('--score', type=str, help='Score problems in JSON file')
    parser.add_argument('--generate', type=int, help='Generate N new problems')
    parser.add_argument('--category', type=str, help='Category for generation',
                       choices=['geometry', 'probability', 'number_theory', 
                               'combinatorics', 'logic_puzzles', 'algebra',
                               'physics', 'mechanics', 'optics', 'waves', 'electricity',
                               'chemistry', 'molecules', 'reactions',
                               'computer_science', 'algorithms', 'data_structures'])
    
    args = parser.parse_args()
    
    if args.score:
        filepath = Path(args.score)
        if not filepath.exists():
            logger.error(f"File not found: {filepath}")
            return
        score_problems_file(filepath)
    
    elif args.generate:
        generate_new_problems(args.generate, args.category)
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
