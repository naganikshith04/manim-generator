#!/usr/bin/env python3
"""
Convert youtube-dsa validated topics to manim-generator problems.json format
"""
import json
from pathlib import Path

def convert_dsa_topic_to_problem(topic, index):
    """
    Convert DSA topic format to manim-generator problem format
    
    Input (DSA topic):
    {
      "title": "What happens in the 100ms after you press a key?",
      "category": "OS/Hardware",
      "hook": "Your keyboard interrupt journey",
      "visual_elements": ["keyboard matrix", "interrupt signal", ...],
      "key_insight": "Every keystroke triggers...",
      "duration_estimate": "75 seconds"
    }
    
    Output (manim problem):
    {
      "id": "dsa_001",
      "category": "dsa",
      "title": "...",
      "hook": "...",
      "problem_statement": "...",
      "solution_steps": [...],
      "answer": "...",
      "visual_description": "...",
      "tags": [...]
    }
    """
    
    # Generate ID
    problem_id = f"dsa_{str(index).zfill(3)}"
    
    # Map DSA category to subcategory tag
    subcategory = topic['category'].lower().replace('/', '_').replace(' ', '_')
    
    # Convert to problem format
    problem = {
        "id": problem_id,
        "category": "dsa",
        "subcategory": subcategory,  # For filtering later
        "difficulty": "medium",  # Most DSA topics are medium complexity
        "title": topic['title'],
        "hook": topic['hook'],
        
        # Problem statement = hook + context
        "problem_statement": f"{topic['hook']}. Let's explore {topic['title'].lower()}.",
        
        # Solution steps from visual elements
        "solution_steps": _generate_solution_steps(topic),
        
        # Answer = key insight
        "answer": topic['key_insight'],
        
        # Visual description from visual_elements
        "visual_description": _format_visual_description(topic['visual_elements']),
        
        # Tags
        "tags": _generate_tags(topic),
        
        # Custom fields for DSA
        "dsa_metadata": {
            "original_category": topic['category'],
            "duration_estimate": topic.get('duration_estimate', '75 seconds'),
            "viral_score": topic.get('scores', {}).get('weighted_score', 0),
            "visual_elements": topic['visual_elements']
        }
    }
    
    # Add validation notes if present
    if 'validation_notes' in topic:
        problem['dsa_metadata']['validation_notes'] = topic['validation_notes']
    
    return problem


def _generate_solution_steps(topic):
    """
    Generate solution steps from visual elements
    
    Example:
    visual_elements: ["keyboard matrix scan", "interrupt signal", "CPU pipeline pause"]
    → solution_steps: [
        "Keyboard matrix detects key press",
        "Hardware interrupt signal sent to CPU",
        "CPU pauses current instruction"
      ]
    """
    steps = []
    
    # If visual elements are provided, use them as step basis
    for element in topic['visual_elements'][:5]:  # Max 5 steps for 60-90 sec video
        # Convert to sentence
        step = element.strip().capitalize()
        if not step.endswith('.'):
            step += '.'
        steps.append(step)
    
    # Add key insight as final step
    steps.append(f"Key insight: {topic['key_insight']}")
    
    return steps


def _format_visual_description(visual_elements):
    """
    Format visual elements into a cohesive description
    
    Example:
    ["keyboard matrix", "interrupt signal", "CPU pipeline"]
    → "Show keyboard matrix scan, interrupt signal flow, and CPU pipeline stages."
    """
    if not visual_elements:
        return "Visualize the concept with clear animations."
    
    elements_str = ", ".join(visual_elements[:4])  # First 4 elements
    return f"Visualize: {elements_str}. Use clear labels and step-by-step animations."


def _generate_tags(topic):
    """Generate searchable tags from topic"""
    tags = ["dsa", "computing", "behind-the-scenes"]
    
    # Add category as tag
    category_parts = topic['category'].lower().split('/')
    tags.extend(category_parts)
    
    # Extract keywords from title
    title_words = topic['title'].lower().split()
    keywords = [w for w in title_words if len(w) > 4 and w not in ['after', 'when', 'what', 'does', 'your', 'from']]
    tags.extend(keywords[:3])
    
    return list(set(tags))  # Remove duplicates


def convert_all_topics():
    """Convert all validated DSA topics to problems.json format"""
    
    # Load validated topics
    dsa_topics_file = Path.home() / 'workspace/youtube-dsa/topics_validated.json'
    
    if not dsa_topics_file.exists():
        print(f"Error: {dsa_topics_file} not found")
        return
    
    with open(dsa_topics_file) as f:
        data = json.load(f)
    
    topics = data.get('topics', [])
    
    print(f"Converting {len(topics)} DSA topics...")
    
    # Convert each topic
    problems = []
    for i, topic in enumerate(topics, start=1):
        problem = convert_dsa_topic_to_problem(topic, i)
        problems.append(problem)
        print(f"  {i:2d}. {problem['id']} - {problem['title'][:50]}...")
    
    # Load existing problems.json
    problems_file = Path('data/problems.json')
    
    if problems_file.exists():
        with open(problems_file) as f:
            existing = json.load(f)
        
        print(f"\nExisting problems: {len(existing)}")
        
        # Check for duplicates
        existing_ids = {p['id'] for p in existing}
        new_ids = {p['id'] for p in problems}
        duplicates = existing_ids & new_ids
        
        if duplicates:
            print(f"Warning: {len(duplicates)} duplicate IDs found: {duplicates}")
            response = input("Overwrite duplicates? (y/n): ")
            if response.lower() != 'y':
                print("Aborting.")
                return
            
            # Remove duplicates from existing
            existing = [p for p in existing if p['id'] not in duplicates]
        
        # Merge
        all_problems = existing + problems
        
    else:
        print("\nNo existing problems.json found, creating new file.")
        all_problems = problems
    
    # Save
    with open(problems_file, 'w') as f:
        json.dump(all_problems, f, indent=2)
    
    print(f"\n✓ Saved {len(all_problems)} total problems to {problems_file}")
    print(f"  - Existing: {len(existing) if problems_file.exists() else 0}")
    print(f"  - New DSA: {len(problems)}")
    
    # Print summary by subcategory
    print("\nDSA Problems by Subcategory:")
    from collections import Counter
    subcats = Counter(p.get('subcategory', 'unknown') for p in problems)
    for subcat, count in subcats.most_common():
        print(f"  {subcat:20s}: {count} problems")
    
    print("\nNext steps:")
    print("  1. Review data/problems.json")
    print("  2. Generate test video:")
    print("     python generate_by_category.py --category dsa --count 1")
    print("  3. Generate batch:")
    print("     python generate_by_category.py --category dsa --count 5")


if __name__ == "__main__":
    convert_all_topics()
