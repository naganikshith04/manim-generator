"""
Quality Validator for Manim video scripts and rendered videos
Provides objective scoring and validation
"""
import re
import ast
from pathlib import Path
from typing import Dict, List, Tuple
import subprocess
import json

# Import layout validator for overlap detection
from src.layout_validator import LayoutValidator


class CodeQualityValidator:
    """Validates Manim script code quality before rendering"""
    
    def __init__(self):
        self.required_sections = ["HOOK", "PROBLEM", "SOLUTION", "ANSWER"]
        self.visual_elements = ["Circle", "Square", "Rectangle", "Triangle", "Polygon", 
                               "Arrow", "Line", "Dot", "NumberLine", "Axes"]
        self.animations = ["Create", "Write", "FadeIn", "FadeOut", "Transform", 
                          "ReplacementTransform", "Rotate", "Flash", "Indicate"]
        
        # NEW: Layout validator for overlap detection
        self.layout_validator = LayoutValidator()
    
    def validate(self, code: str) -> Dict:
        """
        Validate code quality and return score with feedback
        
        Returns:
            {
                "score": int (0-100),
                "grade": str,
                "approved": bool,
                "details": dict,
                "feedback": list
            }
        """
        score = 0
        max_score = 100
        feedback = []
        details = {}
        
        # 1. SYNTAX CHECK (10 points)
        syntax_valid, syntax_msg = self._check_syntax(code)
        if syntax_valid:
            score += 10
            details["syntax"] = "✓ Valid"
        else:
            feedback.append(f"Syntax error: {syntax_msg}")
            details["syntax"] = f"✗ {syntax_msg}"
            # Critical failure - can't render
            return {
                "score": 0,
                "grade": "F",
                "approved": False,
                "details": details,
                "feedback": feedback + ["CRITICAL: Fix syntax errors before rendering"]
            }
        
        # 2. STRUCTURE CHECK (20 points)
        structure_score, structure_feedback = self._check_structure(code)
        score += structure_score
        details["structure"] = f"{structure_score}/20"
        feedback.extend(structure_feedback)
        
        # 3. TEXT WIDTH CONSTRAINTS (10 points) - Reduced from 15 to make room for layout
        width_score, width_feedback = self._check_text_width(code)
        width_score = int(width_score * 10 / 15)  # Scale to 10 points
        score += width_score
        details["text_width"] = f"{width_score}/10"
        if width_score < 7:
            feedback.extend(width_feedback)
        
        # 4. LAYOUT & OVERLAPS (15 points) - NEW!
        layout_result = self.layout_validator.validate_layout(code)
        layout_score = int(layout_result['score'] * 15 / 20)  # Scale to 15 points
        score += layout_score
        details["layout"] = f"{layout_score}/15 ({layout_result['element_count']} elements)"
        
        # Add layout feedback
        if layout_result['issues']:
            feedback.extend(layout_result['issues'])
        if layout_result['warnings'] and layout_score < 10:
            feedback.extend(layout_result['warnings'])
        
        # 5. VISUAL ELEMENTS (20 points) - Reduced from 25
        visual_score, visual_count = self._count_visual_elements(code)
        visual_score = int(visual_score * 20 / 25)  # Scale to 20 points
        score += visual_score
        details["visual_elements"] = f"{visual_count} shapes ({visual_score}/20)"
        if visual_score < 12:
            feedback.append(f"Add more visual elements (current: {visual_count}, need: 3+)")
        
        # 6. ANIMATIONS (20 points)
        animation_score, animation_count = self._count_animations(code)
        score += animation_score
        details["animations"] = f"{animation_count} animations ({animation_score}/20)"
        if animation_score < 10:
            feedback.append(f"Add more animations (current: {animation_count}, need: 5+)")
        
        # 7. TIMING/PACING (5 points) - Reduced from 10
        timing_score, wait_count = self._check_timing(code)
        timing_score = int(timing_score * 5 / 10)  # Scale to 5 points
        score += timing_score
        details["timing"] = f"{wait_count} wait() calls ({timing_score}/5)"
        if timing_score < 3:
            feedback.append(f"Add more self.wait() for better pacing (current: {wait_count}, need: 4+)")
        
        # Determine grade and approval
        grade = self._get_grade(score)
        approved = score >= 70  # Baseline threshold
        
        if not approved:
            feedback.insert(0, f"Score too low ({score}/100). Minimum: 70")
        
        return {
            "score": score,
            "grade": grade,
            "approved": approved,
            "details": details,
            "feedback": feedback,
            "layout_validation": layout_result  # Include full layout details
        }
    
    def _check_syntax(self, code: str) -> Tuple[bool, str]:
        """Check if Python syntax is valid"""
        try:
            ast.parse(code)
            return True, "Valid syntax"
        except SyntaxError as e:
            return False, f"Line {e.lineno}: {e.msg}"
    
    def _check_structure(self, code: str) -> Tuple[int, List[str]]:
        """Check for proper 4-section structure"""
        score = 0
        feedback = []
        
        # Check for section comments
        found_sections = []
        for section in self.required_sections:
            if section in code.upper():
                found_sections.append(section)
                score += 5  # 5 points per section
        
        missing = set(self.required_sections) - set(found_sections)
        if missing:
            feedback.append(f"Missing sections: {', '.join(missing)}")
        
        return score, feedback
    
    def _check_text_width(self, code: str) -> Tuple[int, List[str]]:
        """Check for text width constraints to prevent cutoffs"""
        score = 0
        feedback = []
        
        # Find all Text() creations
        text_pattern = r'Text\([^)]+\)'
        text_matches = re.findall(text_pattern, code)
        
        if not text_matches:
            return 15, []  # No text, no problem
        
        # Count how many have width parameter
        width_count = sum(1 for match in text_matches if 'width=' in match)
        width_ratio = width_count / len(text_matches)
        
        if width_ratio >= 0.8:  # 80%+ have width
            score = 15
        elif width_ratio >= 0.6:  # 60-80%
            score = 10
            feedback.append("Some text missing width constraints - may cause cutoffs")
        elif width_ratio >= 0.4:  # 40-60%
            score = 5
            feedback.append("Many text elements missing width constraints")
        else:
            score = 0
            feedback.append("CRITICAL: Most text missing width constraints - will likely be cut off")
        
        return score, feedback
    
    def _count_visual_elements(self, code: str) -> Tuple[int, int]:
        """Count visual elements (shapes)"""
        count = 0
        for element in self.visual_elements:
            count += len(re.findall(rf'\b{element}\(', code))
        
        # Score: 5 points per element, max 25
        score = min(count * 5, 25)
        return score, count
    
    def _count_animations(self, code: str) -> Tuple[int, int]:
        """Count animation calls"""
        count = 0
        for animation in self.animations:
            count += len(re.findall(rf'\b{animation}\(', code))
        
        # Score: 2 points per animation, max 20
        score = min(count * 2, 20)
        return score, count
    
    def _check_timing(self, code: str) -> Tuple[int, int]:
        """Check for proper pacing with wait() calls"""
        wait_count = len(re.findall(r'self\.wait\(', code))
        
        # Need at least 4 wait calls for good pacing
        if wait_count >= 6:
            score = 10
        elif wait_count >= 4:
            score = 7
        elif wait_count >= 2:
            score = 4
        else:
            score = 0
        
        return score, wait_count
    
    def _get_grade(self, score: int) -> str:
        """Convert score to letter grade"""
        if score >= 90: return "A"
        if score >= 80: return "B"
        if score >= 70: return "C"
        if score >= 60: return "D"
        return "F"


class VideoQualityValidator:
    """Validates rendered video quality"""
    
    def validate(self, video_path: Path) -> Dict:
        """
        Validate rendered video
        
        Returns:
            {
                "approved": bool,
                "details": dict,
                "feedback": list
            }
        """
        feedback = []
        details = {}
        approved = True
        
        # 1. File exists
        if not video_path.exists():
            return {
                "approved": False,
                "details": {"file": "Not found"},
                "feedback": ["Video file was not created"]
            }
        
        details["file"] = "✓ Exists"
        
        # 2. File size check
        size_mb = video_path.stat().st_size / (1024 * 1024)
        details["size"] = f"{size_mb:.1f} MB"
        
        if size_mb < 1:
            feedback.append(f"Warning: Very small file size ({size_mb:.1f}MB) - video may be too short")
            approved = False
        elif size_mb > 100:
            feedback.append(f"Warning: Large file size ({size_mb:.1f}MB) - consider optimizing")
        
        # 3. Duration check (using ffprobe if available)
        duration = self._get_video_duration(video_path)
        if duration:
            details["duration"] = f"{duration:.1f}s"
            if not (45 <= duration <= 60):
                feedback.append(f"Duration {duration:.1f}s outside target range (45-60s)")
                approved = False
        else:
            details["duration"] = "Unable to check"
        
        # 4. Can be opened check
        is_valid = self._check_video_valid(video_path)
        if is_valid:
            details["validity"] = "✓ Valid video file"
        else:
            details["validity"] = "✗ Corrupted or invalid"
            feedback.append("Video file appears corrupted")
            approved = False
        
        return {
            "approved": approved,
            "details": details,
            "feedback": feedback if feedback else ["Video quality checks passed"]
        }
    
    def _get_video_duration(self, video_path: Path) -> float:
        """Get video duration using ffprobe"""
        try:
            cmd = [
                'ffprobe', '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                str(video_path)
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                return float(result.stdout.strip())
        except (subprocess.TimeoutExpired, FileNotFoundError, ValueError):
            pass
        return None
    
    def _check_video_valid(self, video_path: Path) -> bool:
        """Check if video can be opened"""
        try:
            # Try to get video info
            cmd = ['ffprobe', '-v', 'error', str(video_path)]
            result = subprocess.run(cmd, capture_output=True, timeout=5)
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            # If ffprobe not available, just check file exists and has content
            return video_path.exists() and video_path.stat().st_size > 0


class QualityReport:
    """Generate formatted quality reports"""
    
    @staticmethod
    def format_report(code_validation: Dict, video_validation: Dict = None) -> str:
        """Format validation results into readable report"""
        lines = []
        lines.append("=" * 60)
        lines.append("QUALITY VALIDATION REPORT")
        lines.append("=" * 60)
        
        # Code Quality
        lines.append("\n📝 CODE QUALITY")
        lines.append("-" * 60)
        lines.append(f"Score: {code_validation['score']}/100 (Grade: {code_validation['grade']})")
        lines.append(f"Status: {'✓ APPROVED' if code_validation['approved'] else '✗ REJECTED'}")
        lines.append("\nDetails:")
        for key, value in code_validation['details'].items():
            lines.append(f"  • {key}: {value}")
        
        if code_validation['feedback']:
            lines.append("\nFeedback:")
            for item in code_validation['feedback']:
                lines.append(f"  ⚠ {item}")
        
        # Video Quality
        if video_validation:
            lines.append("\n\n🎬 VIDEO QUALITY")
            lines.append("-" * 60)
            lines.append(f"Status: {'✓ APPROVED' if video_validation['approved'] else '✗ REJECTED'}")
            lines.append("\nDetails:")
            for key, value in video_validation['details'].items():
                lines.append(f"  • {key}: {value}")
            
            if video_validation['feedback']:
                lines.append("\nFeedback:")
                for item in video_validation['feedback']:
                    lines.append(f"  ⚠ {item}")
        
        lines.append("\n" + "=" * 60)
        return "\n".join(lines)
    
    @staticmethod
    def save_report(report: str, output_path: Path):
        """Save report to file"""
        output_path.write_text(report, encoding='utf-8')


# Example usage and testing
if __name__ == "__main__":
    # Test code validation
    sample_code = """
from manim import *

config.frame_width = 9
config.frame_height = 16

class TestScene(Scene):
    def construct(self):
        # HOOK
        title = Text("Test Video", font_size=50, width=6, color=YELLOW)
        circle = Circle(radius=1, color=BLUE)
        self.play(Create(circle), Write(title))
        self.wait(2)
        
        # PROBLEM
        problem = Text("What is 2+2?", width=6)
        self.play(FadeIn(problem))
        self.wait(3)
        
        # SOLUTION
        step1 = Text("Add the numbers", width=6)
        self.play(Write(step1))
        self.wait(2)
        
        # ANSWER
        answer = Text("4", font_size=60, color=GREEN)
        self.play(Flash(answer))
        self.wait(2)
    """
    
    validator = CodeQualityValidator()
    result = validator.validate(sample_code)
    
    print(QualityReport.format_report(result))
