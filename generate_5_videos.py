"""
Generate 5 videos - one from each category
"""
import json
from pathlib import Path

# Load problems
with open('data/problems.json') as f:
    problems = json.load(f)

# Pick one from each category
categories = ['probability', 'algebra', 'physics', 'number_theory', 'combinatorics']
selected = []

for category in categories:
    # Find first problem in this category
    for problem in problems:
        if problem.get('category') == category:
            selected.append(problem)
            print(f"{category:15} : {problem['id']:15} - {problem['title']}")
            break

print(f"\nSelected {len(selected)} problems")
