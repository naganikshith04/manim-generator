"""
YouTube Metadata Generator using Claude AI
Generates optimized titles, descriptions, and hashtags for YouTube Shorts
"""
import json
import boto3
from typing import Dict, Optional
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from config import settings


class YouTubeMetadataGenerator:
    """Generate YouTube-optimized metadata using Claude AI"""
    
    def __init__(self):
        """Initialize Claude Bedrock client"""
        self.bedrock = boto3.client(
            service_name='bedrock-runtime',
            region_name='us-east-1'
        )
        self.model_id = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
    
    def generate_metadata(self, problem: Dict) -> Dict[str, str]:
        """
        Generate YouTube-optimized metadata for a video
        
        Args:
            problem: Problem dictionary with title, category, hook, etc.
            
        Returns:
            Dictionary with 'title', 'description', and 'hashtags'
        """
        category = problem.get('category', 'education')
        problem_title = problem.get('title', '')
        hook = problem.get('hook', '')
        problem_statement = problem.get('problem_statement', '')
        answer = problem.get('answer', '')
        
        # Category-specific context
        category_context = {
            'geometry': 'math/geometry',
            'algebra': 'math/algebra',
            'probability': 'math/probability',
            'number_theory': 'math/number theory',
            'combinatorics': 'math/combinatorics',
            'logic_puzzles': 'logic/puzzles',
            'dsa': 'computer science/algorithms',
            'chemistry': 'science/chemistry',
            'physics': 'science/physics'
        }
        
        category_type = category_context.get(category, 'education')
        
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
                    series_day = f" [Day {_day}/30]"
        except Exception:
            pass

        prompt = f"""Generate YouTube Shorts metadata for an educational video.

**Content Details:**
- Hook (USE THIS as basis for title): {hook}
- Topic: {problem_title}
- Category: {category_type}
- Problem: {problem_statement[:200]}
- Answer: {answer[:100]}
- Series marker to append at end of title: "{series_day}"

**Requirements:**
1. **Title** (40-60 characters BEFORE the series marker):
   - Catchy and click-worthy for YouTube Shorts
   - Include emotional hook or curiosity gap
   - Use numbers or questions when possible
   - MUST end with: {series_day}
   - Examples: "This Math Trick Will Blow Your Mind! [Day 1/30]", "99% Get This Wrong! [Day 2/30]"
   
2. **Description** (150-200 words):
   - Start with an engaging hook
   - Briefly explain the problem
   - Tease the solution
   - Call-to-action (like, subscribe, comment)
   - Include problem details at the end
   - Professional and engaging tone
   
3. **Hashtags** (10-15 tags):
   - MUST start with #Shorts (YouTube shows first 3 above the title)
   - Mix of broad and specific tags
   - Include: #Shorts, #Math, #{category}, #MathShorts
   - Trending educational hashtags
   - All on ONE line separated by spaces

**Output Format (JSON):**
{{
  "title": "Your catchy title here",
  "description": "Your engaging description here...",
  "hashtags": "#Shorts #Math #Education #Problem #Challenge #Learning #STEM #Brain #Think #Puzzle #Quiz #Test #Science #Knowledge #Fun"
}}

Generate the metadata now:"""

        try:
            # Call Claude API
            response = self.bedrock.invoke_model(
                modelId=self.model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 1000,
                    "temperature": 0.7,
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                })
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            generated_text = response_body['content'][0]['text']
            
            # Extract JSON from response
            metadata = self._extract_json(generated_text)
            
            if metadata:
                return {
                    'title': metadata.get('title', problem_title)[:100],  # YouTube limit
                    'description': metadata.get('description', hook),
                    'hashtags': metadata.get('hashtags', f'#Shorts #{category.title()} #Education')
                }
            else:
                # Fallback to basic metadata
                return self._generate_fallback_metadata(problem)
                
        except Exception as e:
            print(f"[WARNING] AI metadata generation failed: {e}")
            return self._generate_fallback_metadata(problem)
    
    def _extract_json(self, text: str) -> Optional[Dict]:
        """Extract JSON from AI response"""
        try:
            # Try to find JSON block
            start = text.find('{')
            end = text.rfind('}') + 1
            
            if start >= 0 and end > start:
                json_str = text[start:end]
                return json.loads(json_str)
            
            return None
        except:
            return None
    
    def _generate_fallback_metadata(self, problem: Dict) -> Dict[str, str]:
        """Generate basic metadata as fallback"""
        category = problem.get('category', 'education')
        title = problem.get('title', 'Educational Challenge')
        hook = problem.get('hook', '')
        
        # Use hook as title base — never use problem_id
        hook_text = problem.get('hook', '') or title
        catchy_title = hook_text[:57] + ("..." if len(hook_text) > 57 else "")

        description = f"""{hook_text}

{problem.get('problem_statement', 'A challenging math problem.')}

Drop your answer in the comments!
Subscribe for daily math shorts.

#Shorts #Math #MathShorts #{category.title()} #Education #STEM #MathPuzzle #Brain #Learning #FYP #ForYouPage"""

        hashtags = f"#Shorts #Math #MathShorts #{category.title()} #Education #STEM #MathPuzzle #Brain #Learning #FYP #ForYouPage"
        
        return {
            'title': catchy_title[:100],
            'description': description[:5000],
            'hashtags': hashtags
        }
    
    def batch_generate(self, problems: list[Dict]) -> list[Dict]:
        """Generate metadata for multiple problems"""
        results = []
        
        for i, problem in enumerate(problems, 1):
            print(f"[{i}/{len(problems)}] Generating metadata for {problem.get('id', 'unknown')}...")
            
            metadata = self.generate_metadata(problem)
            
            # Combine problem with metadata
            result = {**problem, **metadata}
            results.append(result)
        
        return results


# CLI tool for testing
if __name__ == "__main__":
    import json
    
    generator = YouTubeMetadataGenerator()
    
    # Load a sample problem
    with open('data/problems.json', 'r', encoding='utf-8') as f:
        problems = json.load(f)
    
    # Test with first problem
    test_problem = problems[0]
    
    print("="*70)
    print("TESTING YOUTUBE METADATA GENERATOR")
    print("="*70)
    print(f"\nOriginal Title: {test_problem['title']}")
    print(f"Category: {test_problem['category']}")
    
    print("\nGenerating AI-optimized metadata...")
    metadata = generator.generate_metadata(test_problem)
    
    print("\n" + "="*70)
    print("GENERATED METADATA")
    print("="*70)
    
    # Save to file to avoid encoding issues
    with open('test_metadata.json', 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    print("\nMetadata saved to: test_metadata.json")
    print(f"Title length: {len(metadata['title'])} characters")
    print(f"Description length: {len(metadata['description'])} characters")
    print("="*70)
