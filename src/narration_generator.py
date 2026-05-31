"""
Synchronized Narration Generator
Creates scene-by-scene narration matching Manim script timing
"""
import re
from pathlib import Path
from typing import Dict, List, Tuple

class NarrationGenerator:
    """Generate synchronized narration matching Manim scenes"""
    
    def __init__(self):
        self.scene_timing = {
            'hook': 8,           # 0-8 seconds
            'problem': 14,       # 8-22 seconds  
            'solution': 26,      # 22-48 seconds
            'answer': 12         # 48-60 seconds
        }
    
    def generate_narration_script(self, problem: Dict, manim_script: str = None) -> str:
        """
        Generate complete narration script matching video structure
        
        Args:
            problem: Problem dictionary
            manim_script: Optional Manim script to analyze for timing
            
        Returns:
            Complete narration text with scene descriptions
        """
        
        narration_parts = []
        
        # SECTION 1: HOOK (0-8 seconds)
        hook = self._generate_hook(problem)
        narration_parts.append(hook)
        
        # SECTION 2: PROBLEM (8-22 seconds)
        problem_intro = self._generate_problem_intro(problem)
        narration_parts.append(problem_intro)
        
        # SECTION 3: SOLUTION (22-48 seconds)
        solution = self._generate_solution_walkthrough(problem)
        narration_parts.append(solution)
        
        # SECTION 4: ANSWER (48-60 seconds)
        answer = self._generate_answer(problem)
        narration_parts.append(answer)
        
        # Join with pauses
        full_narration = "\n\n".join(narration_parts)
        
        return full_narration
    
    def _generate_hook(self, problem: Dict) -> str:
        """Generate engaging hook (8 seconds)"""
        title = problem.get('title', 'Mathematical Problem')
        category = problem.get('category', 'mathematics')
        
        hooks = {
            'geometry': f"Here's a fascinating geometry puzzle. {title}. Can you solve it?",
            'algebra': f"Ready for an algebra challenge? {title}. Let's find out!",
            'probability': f"Think you understand probability? {title}. The answer might surprise you!",
            'number_theory': f"Here's an intriguing number theory problem. {title}. Let's explore!",
            'combinatorics': f"Can you count the possibilities? {title}. Let's see!",
            'logic_puzzles': f"Test your logic with this puzzle. {title}. Think carefully!",
            'dsa': f"Ever wondered how this works? {title}. Let's dive into the details!",
            'chemistry': f"Here's a fascinating chemistry concept. {title}. Let's explore!",
            'physics': f"Ready for some physics? {title}. The answer might surprise you!"
        }
        
        return hooks.get(category, f"{title}. An interesting mathematical challenge!")
    
    def _generate_problem_intro(self, problem: Dict) -> str:
        """Generate problem introduction (14 seconds)"""
        # Use the actual problem statement
        problem_statement = problem.get('problem_statement', '')
        
        if problem_statement:
            # Clean and shorten if too long
            if len(problem_statement) > 200:
                intro = problem_statement[:200] + "..."
            else:
                intro = problem_statement
        else:
            description = problem.get('description', '')
            if description:
                intro = f"{description[:150]}"
            else:
                intro = f"We need to solve this {problem.get('category', 'mathematical')} problem."
        
        # Add thinking prompt
        intro += " Let's work through this step by step."
        
        return intro
    
    def _generate_solution_walkthrough(self, problem: Dict) -> str:
        """Generate solution walkthrough (26 seconds)"""
        steps = problem.get('solution_steps', [])
        
        if not steps or len(steps) == 0:
            # Generate generic solution description
            return self._generate_generic_solution(problem)
        
        # Create narration for actual solution steps
        solution_parts = ["Let's solve this step by step."]
        
        for i, step in enumerate(steps[:4], 1):  # Up to 4 steps
            # Clean the step text
            step_clean = step.replace('\n', ' ').strip()
            
            # Make it more conversational
            if i == 1:
                solution_parts.append(f"First, {step_clean.lower()}.")
            elif i == 2:
                solution_parts.append(f"Next, {step_clean.lower()}.")
            elif i == 3:
                solution_parts.append(f"Then, {step_clean.lower()}.")
            else:
                solution_parts.append(f"Finally, {step_clean.lower()}.")
        
        # Add connecting phrase
        solution_parts.append("And that gives us our answer.")
        
        return " ".join(solution_parts)
    
    def _generate_generic_solution(self, problem: Dict) -> str:
        """Generate generic solution when steps aren't available"""
        category = problem.get('category', 'mathematics')
        
        solutions = {
            'geometry': "We start by drawing the shapes and identifying key measurements. Then we apply geometric formulas to find areas, angles, or lengths. By carefully analyzing the relationships between the shapes, we can derive the answer.",
            'algebra': "We set up the equation with our unknown variables. Then we use algebraic manipulation to isolate the variable. By simplifying step by step, we arrive at the solution.",
            'probability': "First, we identify all possible outcomes. Then we count the favorable outcomes. By dividing favorable by total outcomes, we get the probability.",
            'number_theory': "We analyze the properties of the numbers involved. Using number theory principles and divisibility rules, we can identify the pattern and find the solution.",
            'combinatorics': "We identify what we're counting and the constraints. Using combinatorial formulas and systematic counting, we determine the total number of possibilities.",
            'logic_puzzles': "We examine the clues carefully and eliminate impossible options. Through logical deduction and systematic reasoning, we narrow down to the correct answer.",
            'dsa': "We break down the system architecture and data flow. By visualizing each layer and component interaction, we understand how the process works from start to finish.",
            'chemistry': "We examine the molecular structure and chemical reactions. By analyzing the bonds and electron interactions, we understand the underlying chemistry.",
            'physics': "We identify the forces and physical principles at play. By applying physics laws and equations, we can calculate and understand the phenomenon."
        }
        
        return solutions.get(category, "By applying mathematical principles and working through the problem systematically, we can find the solution. Each step builds on the previous one, leading us to the final answer.")
    
    def _generate_answer(self, problem: Dict) -> str:
        """Generate answer reveal (12 seconds)"""
        answer = problem.get('answer', 'the solution')
        
        answer_text = f"And here's the answer: {answer}."
        
        # Add closing based on answer type
        if any(word in str(answer).lower() for word in ['infinity', 'infinite', 'unlimited']):
            closing = " Surprisingly, there are infinitely many solutions!"
        elif any(char in str(answer) for char in ['√', 'π', 'e']):
            closing = " An elegant mathematical constant!"
        elif str(answer).isdigit() and int(answer) > 1000:
            closing = " That's a remarkably large number!"
        else:
            closing = " Isn't mathematics fascinating?"
        
        return answer_text + closing + " Thanks for solving this with me!"
    
    def estimate_duration(self, narration: str, words_per_minute: int = 150) -> float:
        """
        Estimate narration duration in seconds
        
        Args:
            narration: The narration text
            words_per_minute: Speaking rate (default 150 wpm)
            
        Returns:
            Estimated duration in seconds
        """
        word_count = len(narration.split())
        duration = (word_count / words_per_minute) * 60
        return duration
    
    def generate_with_target_duration(self, problem: Dict, target_duration: float = 60.0) -> str:
        """
        Generate narration targeting specific duration
        
        Args:
            problem: Problem dictionary  
            target_duration: Target duration in seconds
            
        Returns:
            Narration text adjusted for duration
        """
        # Generate initial narration
        narration = self.generate_narration_script(problem)
        
        # Check duration
        current_duration = self.estimate_duration(narration)
        
        # Adjust if needed
        if current_duration < target_duration * 0.8:
            # Too short - add more detail
            narration = self._expand_narration(narration, problem)
        elif current_duration > target_duration * 1.2:
            # Too long - condense
            narration = self._condense_narration(narration)
        
        return narration
    
    def _expand_narration(self, narration: str, problem: Dict) -> str:
        """Add more detail to narration"""
        # Add mathematical context
        context = f"\n\nThis type of {problem.get('category', 'mathematical')} problem teaches us important problem-solving skills and mathematical thinking."
        return narration + context
    
    def _condense_narration(self, narration: str) -> str:
        """Shorten narration while keeping key points"""
        # Remove some detail words
        condensed = narration.replace('very ', '').replace('really ', '').replace('quite ', '')
        # Simplify sentences
        condensed = re.sub(r'\s+', ' ', condensed)
        return condensed


# Test the narration generator
if __name__ == "__main__":
    # Sample problem
    test_problem = {
        'title': 'Square Numbers Visualized',
        'category': 'geometry',
        'description': 'Why does adding consecutive odd numbers always result in a perfect square?',
        'question': 'Find the pattern in 1, 1+3, 1+3+5, 1+3+5+7',
        'solution_steps': [
            'Start with 1 as a single dot',
            'Add 3 dots as an L-shape to form a 2x2 square',
            'Add 5 dots as a larger L-shape to form a 3x3 square',
            'Each odd number forms the next layer of the growing square'
        ],
        'answer': 'Each odd number represents the next layer wrapping around the square'
    }
    
    generator = NarrationGenerator()
    
    print("="*60)
    print("COMPLETE NARRATION SCRIPT")
    print("="*60)
    
    narration = generator.generate_narration_script(test_problem)
    print(narration)
    
    duration = generator.estimate_duration(narration)
    print(f"\n{'='*60}")
    print(f"Estimated Duration: {duration:.1f} seconds")
    print(f"Target: 60 seconds")
    
    # Generate with target duration
    print(f"\n{'='*60}")
    print("DURATION-ADJUSTED NARRATION")
    print("="*60)
    
    adjusted = generator.generate_with_target_duration(test_problem, target_duration=60.0)
    print(adjusted)
    
    adjusted_duration = generator.estimate_duration(adjusted)
    print(f"\n{'='*60}")
    print(f"Adjusted Duration: {adjusted_duration:.1f} seconds")