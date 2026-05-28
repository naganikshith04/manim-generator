"""
Narration Generator V2 - Section-Based Output
Returns narration split into sync-ready sections
"""
import re
from pathlib import Path
from typing import Dict, List

class NarrationGeneratorV2:
    """Generate section-based narration for audio sync"""
    
    def generate_sections(self, problem: Dict) -> Dict[str, str]:
        """
        Generate narration split into sections
        
        Args:
            problem: Problem dictionary
            
        Returns:
            Dict with keys: 'hook', 'problem', 'solution', 'answer'
        """
        sections = {}
        
        # SECTION 1: HOOK (engaging opener)
        sections['hook'] = self._generate_hook(problem)
        
        # SECTION 2: PROBLEM (problem introduction)
        sections['problem'] = self._generate_problem_intro(problem)
        
        # SECTION 3: SOLUTION (step-by-step walkthrough)
        sections['solution'] = self._generate_solution_walkthrough(problem)
        
        # SECTION 4: ANSWER (reveal and closing)
        sections['answer'] = self._generate_answer(problem)
        
        return sections
    
    def _generate_hook(self, problem: Dict) -> str:
        """Generate engaging hook"""
        title = problem.get('title', 'Mathematical Problem')
        category = problem.get('category', 'mathematics')
        
        hooks = {
            'geometry': f"Here's a fascinating geometry puzzle. {title}. Can you solve it?",
            'algebra': f"Ready for an algebra challenge? {title}. Let's find out!",
            'probability': f"Think you understand probability? {title}. The answer might surprise you!",
            'number_theory': f"Here's an intriguing number theory problem. {title}. Let's explore!",
            'combinatorics': f"Can you count the possibilities? {title}. Let's see!",
            'logic_puzzles': f"Test your logic with this puzzle. {title}. Think carefully!",
            'calculus': f"A beautiful calculus problem. {title}. Watch this!",
            'physics': f"An interesting physics puzzle. {title}. Let's solve it!"
        }
        
        return hooks.get(category, f"{title}. An interesting mathematical challenge!")
    
    def _generate_problem_intro(self, problem: Dict) -> str:
        """Generate problem introduction"""
        problem_statement = problem.get('problem_statement', '')
        
        if problem_statement:
            # Clean and format
            intro = problem_statement.strip()
            
            # Add thinking prompt
            if not intro.endswith('.'):
                intro += '.'
            intro += " Let's work through this step by step."
            
        else:
            # Fallback
            description = problem.get('description', '')
            question = problem.get('question', '')
            
            if description:
                intro = f"{description.strip()}. "
            else:
                intro = ""
            
            if question:
                intro += f"{question.strip()}. "
            
            intro += "Let's work through this step by step."
        
        return intro
    
    def _generate_solution_walkthrough(self, problem: Dict) -> str:
        """Generate solution walkthrough"""
        steps = problem.get('solution_steps', [])
        
        if not steps or len(steps) == 0:
            return self._generate_generic_solution(problem)
        
        # Create narration for solution steps
        solution_parts = []
        
        # Opening
        solution_parts.append("Let's solve this step by step.")
        
        # Steps
        step_intros = ["First, ", "Next, ", "Then, ", "After that, ", "Finally, "]
        
        for i, step in enumerate(steps[:5]):  # Up to 5 steps
            step_clean = step.strip()
            
            # Remove leading numbers like "1. " or "Step 1:"
            step_clean = re.sub(r'^(\d+\.|\d+\)|\d+:|\bStep\s+\d+:?)\s*', '', step_clean)
            
            # Make first letter lowercase for flow
            if len(step_clean) > 0:
                step_clean = step_clean[0].lower() + step_clean[1:]
            
            # Add intro phrase
            intro = step_intros[min(i, len(step_intros) - 1)]
            solution_parts.append(intro + step_clean + ".")
        
        # Closing
        solution_parts.append("And that gives us our answer.")
        
        return " ".join(solution_parts)
    
    def _generate_generic_solution(self, problem: Dict) -> str:
        """Generate generic solution when steps aren't available"""
        category = problem.get('category', 'mathematics')
        
        solutions = {
            'geometry': """Let's solve this step by step. First, we identify the key shapes and measurements. 
                          Next, we apply geometric formulas. Then, we calculate areas or angles. 
                          And that gives us our answer.""",
            
            'algebra': """Let's solve this step by step. First, we set up the equation. 
                         Next, we isolate the variable. Then, we simplify to find the solution. 
                         And that gives us our answer.""",
            
            'probability': """Let's solve this step by step. First, we count all possible outcomes. 
                             Next, we identify favorable outcomes. Then, we calculate the probability. 
                             And that gives us our answer.""",
            
            'number_theory': """Let's solve this step by step. First, we analyze the number properties. 
                               Next, we apply divisibility rules. Then, we identify the pattern. 
                               And that gives us our answer.""",
            
            'combinatorics': """Let's solve this step by step. First, we identify what we're counting. 
                               Next, we apply combinatorial formulas. Then, we calculate the total. 
                               And that gives us our answer.""",
            
            'physics': """Let's solve this step by step. First, we identify the physical principles involved. 
                         Next, we apply the relevant equations. Then, we calculate the result. 
                         And that gives us our answer.""",
            
            'calculus': """Let's solve this step by step. First, we set up the calculus problem. 
                          Next, we apply differentiation or integration. Then, we evaluate the result. 
                          And that gives us our answer."""
        }
        
        return solutions.get(category, 
                            """Let's solve this step by step. First, we analyze the problem. 
                               Next, we apply mathematical principles. Then, we find the solution. 
                               And that gives us our answer.""")
    
    def _generate_answer(self, problem: Dict) -> str:
        """Generate answer reveal and closing"""
        answer = problem.get('answer', 'the solution')
        
        # Clean answer display
        answer_display = str(answer).strip()
        
        answer_text = f"And here's the answer: {answer_display}."
        
        # Add contextual closing
        if any(word in answer_display.lower() for word in ['infinity', 'infinite', 'unlimited']):
            closing = " Surprisingly, there are infinitely many solutions!"
        elif any(char in answer_display for char in ['√', 'π', 'e', 'phi']):
            closing = " An elegant mathematical constant!"
        elif answer_display.isdigit() and int(answer_display) > 1000:
            closing = " That's a remarkably large number!"
        elif '/' in answer_display:
            closing = " A beautiful fractional result!"
        else:
            closing = " Isn't mathematics fascinating?"
        
        return answer_text + closing + " Thanks for solving this with me!"
    
    def generate_full_script(self, problem: Dict) -> str:
        """
        Generate complete narration script (all sections joined)
        
        Args:
            problem: Problem dictionary
            
        Returns:
            Full narration text
        """
        sections = self.generate_sections(problem)
        
        # Join with paragraph breaks
        full_script = "\n\n".join([
            sections['hook'],
            sections['problem'],
            sections['solution'],
            sections['answer']
        ])
        
        return full_script
    
    def estimate_duration(self, text: str, words_per_minute: int = 150) -> float:
        """
        Estimate narration duration
        
        Args:
            text: Narration text
            words_per_minute: Speaking rate (default 150 wpm)
            
        Returns:
            Estimated duration in seconds
        """
        word_count = len(text.split())
        duration = (word_count / words_per_minute) * 60
        return duration


# Test the v2 generator
if __name__ == "__main__":
    test_problem = {
        'title': 'The Wheel Radius Mystery',
        'category': 'physics',
        'problem_statement': """The top of your bike wheel is moving faster than the bottom. 
                               Look at a moving bicycle wheel. Why do the top spokes look blurrier 
                               than the bottom spokes?""",
        'solution_steps': [
            "The wheel's center moves forward at constant velocity v",
            "Points on the wheel have two motions: rotation and translation",
            "At the top, both motions add: v_top = v_center + v_rotation = 2v",
            "At the bottom (touching ground), motions cancel: v_bottom = v - v = 0",
            "The top moves twice as fast, creating more motion blur"
        ],
        'answer': 'The top moves at 2v (twice the center speed) while the bottom is instantaneously at rest (0v)'
    }
    
    generator = NarrationGeneratorV2()
    
    print("="*70)
    print("SECTION-BASED NARRATION OUTPUT")
    print("="*70)
    
    sections = generator.generate_sections(test_problem)
    
    total_words = 0
    for section_name, text in sections.items():
        word_count = len(text.split())
        estimated_duration = generator.estimate_duration(text)
        total_words += word_count
        
        print(f"\n[{section_name.upper()}] ({word_count} words, ~{estimated_duration:.1f}s)")
        print("-" * 70)
        print(text)
    
    total_estimated = generator.estimate_duration(" ".join(sections.values()))
    print("\n" + "="*70)
    print(f"TOTAL: {total_words} words, ~{total_estimated:.1f}s estimated")
    print("="*70)
    
    print("\n" + "="*70)
    print("FULL SCRIPT (for reference)")
    print("="*70)
    print(generator.generate_full_script(test_problem))
