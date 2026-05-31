"""
Bulk Problem Generator - Generate trending problems for all categories
Based on research of viral YouTube Shorts content
"""
import json
import boto3
from pathlib import Path
import sys
from datetime import datetime

sys.path.append(str(Path(__file__).parent.parent))
from config import settings

# Trending topics by category (COMPREHENSIVE RESEARCH - 270+ specific problems)
TRENDING_TOPICS = {
    "algebra": [
        "Pattern recognition (Fibonacci without saying it)",
        "Mental math tricks (multiply 97x103 instantly)",
        "Age/time/distance puzzles",
        "Viral shortcuts (why (a+b)^2 != a^2+b^2)",
        "Real-world applications (compound interest, credit cards)",
        "System of equations tricks",
        "Quadratic formula shortcuts",
        "Absolute value paradoxes"
    ],
    "geometry": [
        "Circle-square puzzles (visual appeal)",
        "Visual paradoxes (missing square illusion)",
        "Practical geometry (building height from shadow)",
        "Area without formulas (grid counting)",
        "3D geometry (soccer ball faces)",
        "Triangle inequality applications",
        "Angle chasing tricks",
        "Pythagorean triples"
    ],
    "probability": [
        "Birthday paradox variations",
        "Monty Hall variations",
        "Game theory (Prisoner's Dilemma)",
        "Gambling fallacies (why doubling bets fails)",
        "Conditional probability (boy-girl paradox)",
        "Expected value in daily life",
        "Bayes theorem applications",
        "Simpson's paradox"
    ],
    "number_theory": [
        "Divisibility tricks (by 7, 11, 9)",
        "Famous patterns (Fibonacci, Pascal's Triangle)",
        "Prime mysteries (Goldbach's Conjecture)",
        "Modular arithmetic (clock math, credit card check digits)",
        "Magic squares",
        "Perfect numbers",
        "Twin primes",
        "Chinese remainder theorem"
    ],
    "logic_puzzles": [
        "Liar/truth-teller (two guards, one door)",
        "River crossing (farmer, fox, chicken, grain)",
        "Weighing puzzles (12 balls, 3 weighings)",
        "Lateral thinking (man walks into bar, asks for water)",
        "Hat puzzles (XOR strategy)",
        "Light bulb problems",
        "Prisoner puzzles",
        "Knights and knaves"
    ],
    "combinatorics": [
        "Handshake problems (triangular numbers)",
        "Path counting (grid visual, Pascal's Triangle)",
        "Pigeonhole principle (367 people -> shared birthday)",
        "Permutations vs combinations",
        "Graph theory (seven bridges of Konigsberg)",
        "Derangements",
        "Catalan numbers",
        "Inclusion-exclusion"
    ],
    "dsa": [
        "Two pointer technique",
        "Sliding window problems",
        "Binary search tricks",
        "Dynamic programming basics",
        "Graph algorithms (BFS/DFS)",
        "Memory & Security (deleted passwords in RAM)",
        "CPU & Performance (branch prediction)",
        "Operating Systems (what happens when you press a key)",
        "Networking (ping speed of light limit)"
    ],
    "chemistry": [
        "Visual reactions (elephant toothpaste, chameleon reaction)",
        "Everyday chemistry (why baking soda + vinegar fizzes)",
        "Molecular geometry (water is bent, benzene ring)",
        "pH and indicators (red cabbage test)",
        "States of matter (why ice floats)",
        "Equilibrium",
        "Redox reactions",
        "Organic chemistry"
    ],
    "physics": [
        "Counterintuitive paradoxes (hot water freezes faster)",
        "Projectile motion (monkey and hunter problem)",
        "Energy conservation (roller coaster loops)",
        "Optics illusions (why mirrors flip left-right)",
        "Modern physics (E=mc^2, quantum superposition)",
        "Thermodynamics",
        "Waves and sound",
        "Electromagnetism"
    ]
}

# Current counts (from database status)
CURRENT_COUNTS = {
    "algebra": 2,
    "geometry": 47,
    "probability": 24,
    "number_theory": 24,
    "logic_puzzles": 12,
    "combinatorics": 11,
    "dsa": 30,
    "chemistry": 15,
    "physics": 8
}

TARGET_PER_CATEGORY = 100


class BulkProblemGenerator:
    """Generate trending problems using Claude AI"""
    
    def __init__(self):
        self.bedrock = boto3.client(
            service_name='bedrock-runtime',
            region_name='us-east-1'
        )
        self.model_id = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
    
    def generate_problems(self, category: str, count: int, start_id: int):
        """Generate multiple problems for a category"""
        
        topics = TRENDING_TOPICS.get(category, [])
        topics_str = "\n".join(f"- {t}" for t in topics)
        
        prompt = f"""Generate {count} trending {category} problems for YouTube Shorts based on viral content research.

**Category:** {category}
**Trending Topics (1M+ views):**
{topics_str}

**Requirements:**
1. Each problem must be:
   - Visually engaging (can be animated with Manim)
   - Time-challenge friendly (solvable in 30-60 seconds)
   - Has "aha!" or surprise moment
   - Counterintuitive or clever solution
   - Real-world relevance when possible

2. **Viral Elements:**
   - Curiosity gap ("Can you solve this?")
   - Time pressure ("Solve in 10 seconds")
   - Surprise answer ("Wait, what?!")
   - Challenge format ("Only geniuses get this")

3. **Structure for each problem:**
   - Title: Catchy, curiosity-inducing (NOT boring!)
   - Hook: Engaging opening question
   - Problem Statement: Clear, visual description
   - Solution: Step-by-step explanation
   - Answer: Clear final answer with units
   - Difficulty: easy/medium/hard
   - Tags: 3-5 relevant keywords

**Output Format (JSON array):**
[
  {{
    "title": "Amazing discovery about...",
    "hook": "Can you figure out...",
    "problem_statement": "Given... Find...",
    "solution": "Step 1:... Step 2:...",
    "answer": "The answer is...",
    "difficulty": "medium",
    "tags": ["visualization", "shortcut", "trick"]
  }},
  ...
]

**Examples of GOOD titles:**
- "This Triangle Trick Will Blow Your Mind!"
- "Can You Solve This in 10 Seconds?"
- "99% Get This Probability Wrong!"

**Examples of BAD titles:**
- "Triangle Problem 5"
- "Basic Geometry Exercise"
- "Simple Calculation"

Generate {count} problems now:"""

        try:
            response = self.bedrock.invoke_model(
                modelId=self.model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 4000,
                    "temperature": 0.8,  # Higher for creativity
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                })
            )
            
            response_body = json.loads(response['body'].read())
            generated_text = response_body['content'][0]['text']
            
            # Extract JSON
            problems = self._extract_json(generated_text)
            
            if problems:
                # Add IDs and category
                for i, problem in enumerate(problems):
                    problem_id = f"{category}_{start_id + i:03d}"
                    problem['id'] = problem_id
                    problem['category'] = category
                
                return problems
            else:
                print(f"[ERROR] Could not parse JSON from response")
                return []
                
        except Exception as e:
            print(f"[ERROR] Generation failed: {e}")
            return []
    
    def _extract_json(self, text: str):
        """Extract JSON array from AI response"""
        try:
            # Try to find JSON block
            start = text.find('[')
            end = text.rfind(']') + 1
            
            if start >= 0 and end > start:
                json_str = text[start:end]
                return json.loads(json_str)
            
            return None
        except Exception as e:
            print(f"[WARNING] JSON parse error: {e}")
            return None


def generate_for_category(category: str, target_count: int = TARGET_PER_CATEGORY):
    """Generate problems for a category up to target"""
    
    current = CURRENT_COUNTS.get(category, 0)
    needed = target_count - current
    
    if needed <= 0:
        print(f"[OK] {category}: Already at target ({current}/{target_count})")
        return
    
    print(f"\n{'='*70}")
    print(f"GENERATING: {category.upper()}")
    print(f"{'='*70}")
    print(f"Current: {current}")
    print(f"Target: {target_count}")
    print(f"Needed: {needed}")
    print(f"{'='*70}\n")
    
    generator = BulkProblemGenerator()
    
    # Load existing problems
    problems_file = Path("data/problems.json")
    if problems_file.exists():
        with open(problems_file, 'r', encoding='utf-8') as f:
            all_problems = json.load(f)
    else:
        all_problems = []
    
    # Find highest existing ID for this category
    category_problems = [p for p in all_problems if p.get('category') == category]
    if category_problems:
        # Extract numeric ID from end of problem ID (handles categories with underscores)
        max_id = max(int(p['id'].split('_')[-1]) for p in category_problems)
        start_id = max_id + 1
    else:
        start_id = 1
    
    # Generate in batches of 10
    batch_size = 10
    batches = (needed + batch_size - 1) // batch_size
    
    generated_problems = []
    
    for batch in range(batches):
        batch_count = min(batch_size, needed - len(generated_problems))
        
        print(f"\n[Batch {batch + 1}/{batches}] Generating {batch_count} problems...")
        
        problems = generator.generate_problems(
            category, 
            batch_count, 
            start_id + len(generated_problems)
        )
        
        if problems:
            generated_problems.extend(problems)
            print(f"[OK] Generated {len(problems)} problems")
        else:
            print(f"[ERROR] Batch {batch + 1} failed")
    
    # Save results
    if generated_problems:
        # Add to main problems file
        all_problems.extend(generated_problems)
        
        with open(problems_file, 'w', encoding='utf-8') as f:
            json.dump(all_problems, f, indent=2, ensure_ascii=False)
        
        # Also save category-specific file
        category_file = Path(f"data/{category}_generated.json")
        with open(category_file, 'w', encoding='utf-8') as f:
            json.dump(generated_problems, f, indent=2, ensure_ascii=False)
        
        print(f"\n[OK] Successfully generated {len(generated_problems)} problems for {category}")
        print(f"Saved to: {problems_file}")
        print(f"Backup: {category_file}")
    else:
        print(f"\n[ERROR] No problems generated for {category}")


def main():
    """Main bulk generation function"""
    
    print("="*70)
    print("BULK PROBLEM GENERATOR - TRENDING CONTENT")
    print("="*70)
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Target: 100 problems per category")
    print(f"Total target: 900 problems\n")
    
    # Show current status
    print("Current Status:")
    total_current = 0
    total_needed = 0
    for category in sorted(CURRENT_COUNTS.keys()):
        current = CURRENT_COUNTS[category]
        needed = TARGET_PER_CATEGORY - current
        total_current += current
        total_needed += needed
        status = "[URGENT]" if needed > 90 else ("[HIGH]" if needed > 70 else "[OK]")
        print(f"  {category:15} {current:3}/{TARGET_PER_CATEGORY}  (need {needed:2})  {status}")
    
    print(f"\nTotal: {total_current}/900 ({total_current*100//900}%)")
    print(f"Needed: {total_needed} problems")
    
    print("\n" + "="*70)
    print("GENERATION STRATEGY")
    print("="*70)
    print("\nPriority:")
    print("1. Algebra (need 98) - URGENT!")
    print("2. Physics (need 92) - URGENT!")
    print("3. Logic/Combinatorics/Chemistry (need 85+)")
    print("4. Others (need 70-76)")
    
    print("\n" + "="*70)
    choice = input("\nGenerate for:\n1. Single category\n2. All math categories (6 categories)\n3. All science categories (3 categories)\n4. All categories to 100 (900 total)\n5. Custom\n\nChoice (1-5): ")
    
    if choice == "1":
        category = input("Category name: ").strip().lower()
        if category in CURRENT_COUNTS:
            generate_for_category(category)
        else:
            print(f"[ERROR] Unknown category: {category}")
    
    elif choice == "2":
        print("\n[OK] Generating all math categories...")
        math_cats = ["algebra", "geometry", "probability", "number_theory", "logic_puzzles", "combinatorics"]
        for category in math_cats:
            generate_for_category(category)
    
    elif choice == "3":
        print("\n[OK] Generating all science categories...")
        science_cats = ["chemistry", "physics", "dsa"]
        for category in science_cats:
            generate_for_category(category)
    
    elif choice == "4":
        print("\n[OK] Generating all categories to 100...")
        confirm = input("This will generate ~727 problems. Continue? (y/n): ")
        if confirm.lower() == 'y':
            for category in sorted(CURRENT_COUNTS.keys()):
                generate_for_category(category)
        else:
            print("Cancelled.")
    
    elif choice == "5":
        category = input("Category: ").strip().lower()
        count = int(input("Target count: "))
        if category in CURRENT_COUNTS:
            generate_for_category(category, count)
        else:
            print(f"[ERROR] Unknown category: {category}")
    
    else:
        print("[ERROR] Invalid choice")
    
    print("\n" + "="*70)
    print("GENERATION COMPLETE")
    print("="*70)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[CANCELLED] Operation interrupted")
        sys.exit(1)
