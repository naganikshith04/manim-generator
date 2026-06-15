"""
Add YouTube-optimized metadata to problems

Generates clickbait titles, engaging descriptions, and trending hashtags
for each problem in the database using Anthropic Claude.

Usage:
    python add_youtube_metadata.py --all
    python add_youtube_metadata.py --problem-id geometry_027
    python add_youtube_metadata.py --category geometry
"""

import json
import argparse
from pathlib import Path
from anthropic import Anthropic

# Initialize Anthropic client
client = Anthropic()

YOUTUBE_METADATA_PROMPT = """You are a YouTube Shorts expert specializing in viral math content.

Given this math problem, generate optimized YouTube metadata:

**Problem Details:**
- ID: {problem_id}
- Title: {title}
- Category: {category}
- Statement: {statement}
- Answer: {answer}
- Difficulty: {difficulty}

**Generate:**

1. **YouTube Title** (40-60 chars, hook-first, use emoji):
   - Start with the hook/surprise
   - Use numbers, questions, or bold claims
   - 1-2 relevant emoji
   - Example: "This Pizza Trick Will Blow Your Mind 🍕🤯"

2. **Description** (150-300 chars):
   - First sentence: Hook question or bold statement
   - Second sentence: What viewers will learn
   - Third sentence: Call to action
   - Keep it punchy and engaging
   - Example: "Ever wondered why all pizza slices are equal? The Pizza Theorem proves it mathematically! Watch to see the geometry behind your favorite food. Subscribe for daily math shorts!"

3. **Hashtags** (8-12 tags):
   - Mix of trending (#mathshorts #fyp #mindblown)
   - Niche/specific (#{category} #specific-concept)
   - Broad discovery (#mathematics #education #science)
   - DO NOT include generic tags like #shorts (YouTube auto-adds)
   - Format as array of strings WITHOUT # symbol
   - Example: ["pizzatheorem", "geometry", "mathshorts", "fyp", "mindblown", "circles", "mathematics", "visualization"]

**IMPORTANT:**
- Title MUST be 40-60 characters
- Description MUST be 150-300 characters
- Return ONLY valid JSON with keys: title, description, hashtags
- NO explanations, NO markdown, ONLY the JSON object

Example output:
{
  "title": "The Pizza Theorem Will Blow Your Mind 🍕🤯",
  "description": "Ever wondered why pizza slices are always equal? The Pizza Theorem proves it mathematically! See the geometry behind your favorite food. Subscribe for daily math magic! 🔔",
  "hashtags": ["pizzatheorem", "geometry", "mathshorts", "fyp", "mindblown", "circles", "mathematics", "visualization", "science", "education"]
}
"""

def generate_youtube_metadata(problem: dict) -> dict:
    """Generate YouTube metadata for a single problem"""
    
    prompt = YOUTUBE_METADATA_PROMPT.format(
        problem_id=problem.get('id', 'unknown'),
        title=problem.get('title', 'Math Problem'),
        category=problem.get('category', 'mathematics'),
        statement=problem.get('problem_statement', 'A fascinating problem!'),
        answer=problem.get('answer', 'Watch to find out!'),
        difficulty=problem.get('difficulty', 'medium')
    )
    
    try:
        message = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        # Extract JSON from response
        response_text = message.content[0].text.strip()
        
        # Parse JSON
        metadata = json.loads(response_text)
        
        # Validate structure
        if not all(k in metadata for k in ['title', 'description', 'hashtags']):
            raise ValueError("Missing required keys in metadata")
        
        # Add # to hashtags
        metadata['hashtags'] = [f"{tag}" if not tag.startswith('#') else tag for tag in metadata['hashtags']]
        
        return metadata
        
    except Exception as e:
        print(f"[ERROR] Failed to generate metadata for {problem.get('id')}: {e}")
        return None

def add_metadata_to_problems(problems_file: Path, problem_id: str = None, 
                            category: str = None, force: bool = False):
    """Add YouTube metadata to problems"""
    
    # Load problems
    with open(problems_file, 'r', encoding='utf-8') as f:
        problems = json.load(f)
    
    # Filter problems
    if problem_id:
        problems_to_update = [p for p in problems if p.get('id') == problem_id]
        if not problems_to_update:
            print(f"[ERROR] Problem {problem_id} not found")
            return
    elif category:
        problems_to_update = [p for p in problems if p.get('category') == category]
        if not problems_to_update:
            print(f"[ERROR] No problems found in category {category}")
            return
    else:
        # All problems without youtube_metadata or force update
        if force:
            problems_to_update = problems
        else:
            problems_to_update = [p for p in problems if 'youtube_metadata' not in p]
    
    print(f"\n{'='*70}")
    print(f"Adding YouTube metadata to {len(problems_to_update)} problem(s)")
    print(f"{'='*70}\n")
    
    # Update each problem
    updated_count = 0
    failed_count = 0
    
    for i, problem in enumerate(problems_to_update, 1):
        prob_id = problem.get('id', 'unknown')
        print(f"[{i}/{len(problems_to_update)}] Processing: {prob_id}")
        print(f"   Title: {problem.get('title', 'N/A')}")
        
        # Generate metadata
        metadata = generate_youtube_metadata(problem)
        
        if metadata:
            # Update problem in main list
            for p in problems:
                if p.get('id') == prob_id:
                    p['youtube_metadata'] = metadata
                    print(f"   ✅ Added metadata:")
                    print(f"      Title: {metadata['title']}")
                    print(f"      Hashtags: {len(metadata['hashtags'])} tags")
                    updated_count += 1
                    break
        else:
            print(f"   ❌ Failed to generate metadata")
            failed_count += 1
        
        print()
    
    # Save updated problems
    backup_file = problems_file.with_suffix('.backup.json')
    problems_file.rename(backup_file)
    print(f"[BACKUP] Original saved to: {backup_file}")
    
    with open(problems_file, 'w', encoding='utf-8') as f:
        json.dump(problems, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*70}")
    print(f"YouTube Metadata Update Complete")
    print(f"{'='*70}")
    print(f"✅ Updated: {updated_count}")
    print(f"❌ Failed: {failed_count}")
    print(f"📁 Saved to: {problems_file}")
    print(f"{'='*70}\n")

def main():
    parser = argparse.ArgumentParser(description='Add YouTube metadata to problems')
    parser.add_argument('--all', action='store_true', 
                       help='Add metadata to all problems without it')
    parser.add_argument('--problem-id', type=str,
                       help='Add metadata to specific problem ID')
    parser.add_argument('--category', type=str,
                       help='Add metadata to all problems in category')
    parser.add_argument('--force', action='store_true',
                       help='Regenerate metadata even if it exists')
    parser.add_argument('--problems-file', type=Path,
                       default=Path('data/problems.json'),
                       help='Path to problems.json (default: data/problems.json)')
    
    args = parser.parse_args()
    
    if not args.problems_file.exists():
        print(f"[ERROR] Problems file not found: {args.problems_file}")
        return
    
    if args.all:
        add_metadata_to_problems(args.problems_file, force=args.force)
    elif args.problem_id:
        add_metadata_to_problems(args.problems_file, problem_id=args.problem_id, force=args.force)
    elif args.category:
        add_metadata_to_problems(args.problems_file, category=args.category, force=args.force)
    else:
        print("Error: Must specify --all, --problem-id, or --category")
        parser.print_help()

if __name__ == '__main__':
    main()
