"""
Shorts/Reels Quality Validator

Validates videos for viral short-form potential:
- Hook impact
- Visual engagement
- Pacing
- Surprise factor
- Mobile readability
"""
import re
from typing import Dict, List
import ast


class ShortsQualityValidator:
    """Validate Manim scripts for shorts/reels viral potential"""
    
    def __init__(self):
        self.min_viral_score = 70  # Out of 100
    
    def validate(self, script: str) -> Dict:
        """
        Validate script for shorts/reels quality
        
        Returns:
            {
                'score': int (0-100),
                'grade': str (A-F),
                'approved': bool,
                'feedback': List[str],
                'viral_potential': str (LOW/MEDIUM/HIGH),
                'breakdown': Dict
            }
        """
        feedback = []
        breakdown = {}
        
        # 1. Hook Impact (25 points)
        hook_score = self._check_hook_impact(script)
        breakdown['hook'] = hook_score
        if hook_score < 15:
            feedback.append("CRITICAL: Hook not grabbing attention fast enough!")
        elif hook_score < 20:
            feedback.append("Hook could be more impactful (needs instant visual)")
        
        # 2. Visual vs Text Balance (20 points)
        visual_score = self._check_visual_priority(script)
        breakdown['visual'] = visual_score
        if visual_score < 10:
            feedback.append("CRITICAL: Too text-heavy! Show with shapes, not words.")
        elif visual_score < 15:
            feedback.append("Need more visual elements, less text")
        
        # 3. Pacing (20 points)
        pacing_score = self._check_pacing(script)
        breakdown['pacing'] = pacing_score
        if pacing_score < 10:
            feedback.append("CRITICAL: Too slow! No wait() > 2s allowed.")
        elif pacing_score < 15:
            feedback.append("Pacing could be faster (shorten animations)")
        
        # 4. Mobile Readability (15 points)
        mobile_score = self._check_mobile_readability(script)
        breakdown['mobile'] = mobile_score
        if mobile_score < 8:
            feedback.append("Text too small or too many words per screen")
        
        # 5. Surprise Factor (10 points)
        surprise_score = self._check_surprise_factor(script)
        breakdown['surprise'] = surprise_score
        if surprise_score < 5:
            feedback.append("Needs more visual surprise/transformation")
        
        # 6. Energy Level (10 points)
        energy_score = self._check_energy_level(script)
        breakdown['energy'] = energy_score
        if energy_score < 5:
            feedback.append("Low energy - use Flash, Rotate, Transform more")
        
        # Total score
        total_score = sum(breakdown.values())
        
        # Grade
        if total_score >= 90:
            grade = 'A'
            viral_potential = 'HIGH'
        elif total_score >= 80:
            grade = 'B'
            viral_potential = 'MEDIUM-HIGH'
        elif total_score >= 70:
            grade = 'C'
            viral_potential = 'MEDIUM'
        elif total_score >= 60:
            grade = 'D'
            viral_potential = 'LOW-MEDIUM'
        else:
            grade = 'F'
            viral_potential = 'LOW'
        
        approved = total_score >= self.min_viral_score
        
        if not approved:
            feedback.insert(0, f"REJECTED: Score {total_score}/100 < {self.min_viral_score} (needs viral optimization)")
        
        return {
            'score': total_score,
            'grade': grade,
            'approved': approved,
            'feedback': feedback,
            'viral_potential': viral_potential,
            'breakdown': breakdown
        }
    
    def _check_hook_impact(self, script: str) -> int:
        """
        Check if hook grabs attention in first 3 seconds (25 points max)
        
        Good hook:
        - Instant visual (self.add or run_time < 0.5)
        - Big shapes
        - Movement immediately
        - Short question text
        """
        score = 0
        
        # Extract Section 1 (Hook)
        hook_match = re.search(
            r'# SECTION 1:.*?\n(.*?)# SECTION 2:',
            script,
            re.DOTALL
        )
        
        if not hook_match:
            return 0
        
        hook_code = hook_match.group(1)
        
        # Check for instant appearance (self.add)
        if 'self.add(' in hook_code:
            score += 8  # Instant impact
        
        # Check for fast animations (run_time < 1)
        fast_animations = len(re.findall(r'run_time\s*=\s*0\.[3-8]', hook_code))
        score += min(fast_animations * 2, 6)  # Up to 6 points
        
        # Check for movement (Rotate, Transform, scale)
        movements = len(re.findall(r'(Rotate|Transform|scale|shift)', hook_code))
        score += min(movements * 2, 6)  # Up to 6 points
        
        # Check text brevity (short question)
        long_texts = len(re.findall(r'Text\([^)]{80,}?\)', hook_code))
        if long_texts == 0:
            score += 5  # No long text = good
        
        return min(score, 25)
    
    def _check_visual_priority(self, script: str) -> int:
        """
        Check visual vs text balance (20 points max)
        
        Good ratio:
        - Many shapes (Circle, Square, Polygon, etc.)
        - Few Text objects
        - Visual transformations
        """
        score = 0
        
        # Count visual elements
        shapes = len(re.findall(r'(Circle|Square|Rectangle|Triangle|Polygon|Arrow|Line|Dot)\(', script))
        texts = len(re.findall(r'Text\(', script))
        
        # Ratio: shapes should be 2-3x more than text
        if shapes > texts * 2:
            score += 10
        elif shapes > texts:
            score += 6
        else:
            score += 2  # Too text-heavy
        
        # Check for visual transformations
        transforms = len(re.findall(r'(Transform|ReplacementTransform|MoveToTarget)', script))
        score += min(transforms * 2, 5)
        
        # Check for visual effects
        effects = len(re.findall(r'(Flash|Indicate|FocusOn|Circumscribe)', script))
        score += min(effects * 2, 5)
        
        return min(score, 20)
    
    def _check_pacing(self, script: str) -> int:
        """
        Check if pacing is fast enough (20 points max)
        
        Good pacing:
        - No wait() > 2s
        - Short run_time values
        - Constant motion
        """
        score = 20  # Start with full score, deduct for problems
        
        # Check for long waits (bad!)
        long_waits = re.findall(r'wait\((\d+\.?\d*)\)', script)
        for wait_time in long_waits:
            if float(wait_time) > 2.5:
                score -= 4  # Heavy penalty
            elif float(wait_time) > 2.0:
                score -= 2
        
        # Check for slow animations
        slow_animations = re.findall(r'run_time\s*=\s*(\d+\.?\d*)', script)
        for run_time in slow_animations:
            if float(run_time) > 2.5:
                score -= 3
            elif float(run_time) > 2.0:
                score -= 1
        
        return max(score, 0)
    
    def _check_mobile_readability(self, script: str) -> int:
        """
        Check if text is readable on mobile (15 points max)
        
        Good mobile text:
        - font_size >= 40
        - width <= 7
        - Short text strings
        """
        score = 0
        
        # Check font sizes
        font_sizes = re.findall(r'font_size\s*=\s*(\d+)', script)
        large_fonts = sum(1 for size in font_sizes if int(size) >= 40)
        small_fonts = sum(1 for size in font_sizes if int(size) < 40)
        
        if large_fonts > small_fonts * 2:
            score += 8
        elif large_fonts > small_fonts:
            score += 5
        else:
            score += 2
        
        # Check text width
        widths = re.findall(r'width\s*=\s*(\d+\.?\d*)', script)
        safe_widths = sum(1 for width in widths if float(width) <= 7)
        score += min(safe_widths, 7)
        
        return min(score, 15)
    
    def _check_surprise_factor(self, script: str) -> int:
        """
        Check for visual surprises (10 points max)
        
        Surprises:
        - Transforms that change shape type
        - Rotations
        - Flash effects
        - Unexpected reveals
        """
        score = 0
        
        # Check for transforms
        transforms = len(re.findall(r'Transform\(', script))
        score += min(transforms * 2, 4)
        
        # Check for rotations
        rotations = len(re.findall(r'Rotate\(', script))
        score += min(rotations * 2, 3)
        
        # Check for flash effects
        flashes = len(re.findall(r'Flash\(', script))
        score += min(flashes * 2, 3)
        
        return min(score, 10)
    
    def _check_energy_level(self, script: str) -> int:
        """
        Check overall energy (10 points max)
        
        High energy:
        - Many animations
        - Flash/effects
        - Fast movements
        - Bright colors
        """
        score = 0
        
        # Count total animations
        animations = len(re.findall(r'self\.play\(', script))
        score += min(animations // 5, 4)  # 1 point per 5 animations
        
        # Check for high-energy effects
        high_energy = len(re.findall(r'(Flash|Rotate|scale|Indicate)', script))
        score += min(high_energy // 2, 3)
        
        # Check for bright colors
        bright_colors = len(re.findall(r'(YELLOW|CYAN|PINK|PURPLE|GOLD|ORANGE)', script))
        score += min(bright_colors // 3, 3)
        
        return min(score, 10)


# Test
if __name__ == "__main__":
    # Good shorts script (should score high)
    good_script = """
from manim import *

class MathShort_test(Scene):
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # SECTION 1: HOOK (0-3s)
        shape = Circle(radius=2, color=YELLOW)
        self.add(shape)  # Instant!
        self.play(Rotate(shape, PI), run_time=0.8)
        question = Text("Wait... WHAT?!", font_size=70, color=CYAN, width=6)
        self.play(Write(question), run_time=0.5)
        self.wait(1.7)
        
        # SECTION 2: PROBLEM (3-18s)
        self.play(FadeOut(question, shape), run_time=0.5)
        puzzle = Square(side_length=3, color=PURPLE)
        self.play(Create(puzzle), run_time=1)
        self.play(Transform(puzzle, Circle(radius=2)), run_time=1.5)
        label = Text("How?", font_size=60, width=5)
        self.play(FadeIn(label), run_time=0.5)
        self.wait(1.5)
        
        # SECTION 3: SOLUTION (18-53s)
        self.play(Flash(puzzle), run_time=0.8)
        self.play(puzzle.animate.scale(1.5), run_time=1)
        
        # SECTION 4: PAYOFF (53-60s)
        answer = Text("MIND BLOWN!", font_size=80, color=GOLD)
        self.play(Write(answer), Flash(puzzle), run_time=1.5)
        self.wait(1.5)
    """
    
    # Bad shorts script (should score low)
    bad_script = """
from manim import *

class MathShort_test(Scene):
    def construct(self):
        # SECTION 1: HOOK (0-8s) - Too slow!
        title = Text("Here is an interesting mathematical problem that we will explore today", font_size=32)
        self.play(Write(title), run_time=3)
        self.wait(5)  # Way too long!
        
        # SECTION 2: PROBLEM - Too text-heavy!
        problem = Text("Lorem ipsum dolor sit amet consectetur adipiscing elit", font_size=28, width=8)
        self.play(FadeIn(problem), run_time=2)
        self.wait(4)
        
        # No visual elements, no energy!
    """
    
    validator = ShortsQualityValidator()
    
    print("="*60)
    print("TESTING SHORTS QUALITY VALIDATOR")
    print("="*60)
    
    print("\n1. GOOD SHORTS SCRIPT:")
    good_result = validator.validate(good_script)
    print(f"Score: {good_result['score']}/100")
    print(f"Grade: {good_result['grade']}")
    print(f"Viral Potential: {good_result['viral_potential']}")
    print(f"Approved: {good_result['approved']}")
    print(f"Breakdown: {good_result['breakdown']}")
    if good_result['feedback']:
        print("Feedback:")
        for fb in good_result['feedback']:
            print(f"  - {fb}")
    
    print("\n2. BAD SHORTS SCRIPT:")
    bad_result = validator.validate(bad_script)
    print(f"Score: {bad_result['score']}/100")
    print(f"Grade: {bad_result['grade']}")
    print(f"Viral Potential: {bad_result['viral_potential']}")
    print(f"Approved: {bad_result['approved']}")
    print(f"Breakdown: {bad_result['breakdown']}")
    if bad_result['feedback']:
        print("Feedback:")
        for fb in bad_result['feedback']:
            print(f"  - {fb}")
