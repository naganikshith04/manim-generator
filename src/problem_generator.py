"""
Problem selection and management module
"""
import json
import random
from pathlib import Path
from typing import List, Dict, Optional
import sys
sys.path.append(str(Path(__file__).parent.parent))

from config import settings


class ProblemGenerator:
    """Select and manage math problems for video generation"""
    
    def __init__(self, problems_file: Optional[Path] = None):
        self.problems_file = problems_file or settings.DATA_DIR / "problems.json"
        self.problems = self._load_problems()
        self.used_problems_file = settings.DATA_DIR / "used_problems.json"
        self.used_problems = self._load_used_problems()
    
    def _load_problems(self) -> List[Dict]:
        """Load problems from JSON file"""
        if not self.problems_file.exists():
            raise FileNotFoundError(f"Problems file not found: {self.problems_file}")
        
        with open(self.problems_file, 'r', encoding='utf-8') as f:
            problems = json.load(f)
        
        print(f"Loaded {len(problems)} problems from database")
        return problems
    
    def _load_used_problems(self) -> List[str]:
        """Load list of already used problem IDs"""
        if not self.used_problems_file.exists():
            return []
        
        with open(self.used_problems_file, 'r', encoding='utf-8') as f:
            used = json.load(f)
        
        return used.get('used_ids', [])
    
    def _save_used_problems(self):
        """Save list of used problem IDs"""
        self.used_problems_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.used_problems_file, 'w', encoding='utf-8') as f:
            json.dump({'used_ids': self.used_problems}, f, indent=2)
    
    def select_problems(self, count: int = 10, category: Optional[str] = None,
                       difficulty: Optional[str] = None, avoid_repeats: bool = True) -> List[Dict]:
        """
        Select problems for video generation
        
        Args:
            count: Number of problems to select
            category: Filter by category (geometry, probability, etc.)
            difficulty: Filter by difficulty (easy, medium, hard)
            avoid_repeats: Skip problems that have been used before
            
        Returns:
            List of selected problem dictionaries
        """
        # Filter problems
        available = self.problems.copy()
        
        if category:
            available = [p for p in available if p['category'] == category]
        
        if difficulty:
            available = [p for p in available if p['difficulty'] == difficulty]
        
        if avoid_repeats:
            available = [p for p in available if p['id'] not in self.used_problems]
        
        # If not enough unused problems, reset and allow repeats
        if len(available) < count:
            print(f"Warning: Only {len(available)} unused problems available. Resetting used list.")
            self.used_problems = []
            available = self.problems.copy()
            
            if category:
                available = [p for p in available if p['category'] == category]
            if difficulty:
                available = [p for p in available if p['difficulty'] == difficulty]
        
        # Randomly select problems
        selected = random.sample(available, min(count, len(available)))
        
        # Mark as used
        for problem in selected:
            if problem['id'] not in self.used_problems:
                self.used_problems.append(problem['id'])
        
        self._save_used_problems()
        
        print(f"Selected {len(selected)} problems")
        for p in selected:
            print(f"  - {p['id']}: {p['title']} ({p['category']}, {p['difficulty']})")
        
        return selected
    
    def get_problem_by_id(self, problem_id: str) -> Optional[Dict]:
        """Get a specific problem by ID"""
        for problem in self.problems:
            if problem['id'] == problem_id:
                return problem
        return None
    
    def get_categories(self) -> List[str]:
        """Get list of all available categories"""
        categories = set(p['category'] for p in self.problems)
        return sorted(list(categories))
    
    def get_problems_by_category(self, category: str) -> List[Dict]:
        """Get all problems in a specific category"""
        return [p for p in self.problems if p['category'] == category]
    
    def get_statistics(self) -> Dict:
        """Get statistics about the problem database"""
        stats = {
            'total_problems': len(self.problems),
            'used_problems': len(self.used_problems),
            'unused_problems': len(self.problems) - len(self.used_problems),
            'categories': {},
            'difficulties': {}
        }
        
        for problem in self.problems:
            cat = problem['category']
            diff = problem['difficulty']
            
            stats['categories'][cat] = stats['categories'].get(cat, 0) + 1
            stats['difficulties'][diff] = stats['difficulties'].get(diff, 0) + 1
        
        return stats


# Example usage
if __name__ == "__main__":
    generator = ProblemGenerator()
    
    # Show statistics
    stats = generator.get_statistics()
    print("\n=== Problem Database Statistics ===")
    print(f"Total problems: {stats['total_problems']}")
    print(f"Used problems: {stats['used_problems']}")
    print(f"Unused problems: {stats['unused_problems']}")
    print(f"\nCategories: {stats['categories']}")
    print(f"Difficulties: {stats['difficulties']}")
    
    # Select 5 random problems
    print("\n=== Selecting 5 Random Problems ===")
    selected = generator.select_problems(count=5)
    
    # Show first selected problem in detail
    if selected:
        print(f"\n=== Example Problem: {selected[0]['title']} ===")
        problem = selected[0]
        print(f"Hook: {problem['hook']}")
        print(f"Problem: {problem['problem_statement']}")
        print(f"Answer: {problem['answer']}")
