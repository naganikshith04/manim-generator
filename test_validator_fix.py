"""Test the fixed layout validator"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from layout_validator_fixed import LayoutValidatorFixed

# Test case 1: Element created then positioned on next line
test_code_multiline = """
from manim import *

class TestScene(Scene):
    def construct(self):
        # Elements positioned on separate lines
        text1 = Text("Hello")
        text1.shift(UP*2)
        
        text2 = Text("World")
        text2.shift(DOWN*2)
        
        circle = Circle()
        circle.move_to(ORIGIN)
"""

# Test case 2: Elements with next_to (should not flag as overlap)
test_code_next_to = """
from manim import *

class TestScene(Scene):
    def construct(self):
        title = Text("Title").to_edge(UP)
        line1 = Text("Line 1").next_to(title, DOWN)
        line2 = Text("Line 2").next_to(line1, DOWN)
"""

# Test case 3: Multiple elements at ORIGIN (should flag)
test_code_origin_overlap = """
from manim import *

class TestScene(Scene):
    def construct(self):
        text1 = Text("Hello")
        text2 = Text("World")
        text3 = Text("Foo")
        # All at ORIGIN - should flag overlap
"""

def test_validator():
    validator = LayoutValidatorFixed()
    
    print("="*60)
    print("TEST 1: Multi-line positioning (should PASS)")
    print("="*60)
    result1 = validator.validate_layout(test_code_multiline)
    print(f"Score: {result1['score']}/20")
    print(f"Approved: {result1['approved']}")
    print(f"Issues: {result1['issues']}")
    print(f"Elements found: {result1['element_count']}")
    print()
    
    print("="*60)
    print("TEST 2: Next_to positioning (should PASS)")
    print("="*60)
    result2 = validator.validate_layout(test_code_next_to)
    print(f"Score: {result2['score']}/20")
    print(f"Approved: {result2['approved']}")
    print(f"Issues: {result2['issues']}")
    print(f"Elements found: {result2['element_count']}")
    print()
    
    print("="*60)
    print("TEST 3: ORIGIN overlaps (should FAIL)")
    print("="*60)
    result3 = validator.validate_layout(test_code_origin_overlap)
    print(f"Score: {result3['score']}/20")
    print(f"Approved: {result3['approved']}")
    print(f"Issues: {result3['issues']}")
    print(f"Elements found: {result3['element_count']}")
    print()
    
    # Summary
    print("="*60)
    print("SUMMARY")
    print("="*60)
    tests_passed = 0
    if result1['approved']:
        print("✓ Test 1 PASSED (multi-line positioning)")
        tests_passed += 1
    else:
        print("✗ Test 1 FAILED (should have passed)")
    
    if result2['approved']:
        print("✓ Test 2 PASSED (next_to positioning)")
        tests_passed += 1
    else:
        print("✗ Test 2 FAILED (should have passed)")
    
    if not result3['approved']:
        print("✓ Test 3 PASSED (correctly rejected overlaps)")
        tests_passed += 1
    else:
        print("✗ Test 3 FAILED (should have been rejected)")
    
    print(f"\nTests passed: {tests_passed}/3")
    return tests_passed == 3

if __name__ == '__main__':
    success = test_validator()
    sys.exit(0 if success else 1)
